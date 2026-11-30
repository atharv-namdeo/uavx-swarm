"""Onboard autonomy for a single UAV.

A UAV only acts on what it knows locally: its own position and battery, the
last task it received from the GCS, and how long ago it last heard the GCS.
Safety decisions (return-to-home on low battery, lost-link recovery,
geofence clamping, failsafe emergency landing) are taken onboard and
override any GCS task.
"""

import math

from . import config as C

# Flight status
READY = "READY"          # on the pad, fresh pack, waiting for a task
ACTIVE = "ACTIVE"        # airborne, executing a task
RTH = "RTH"              # returning home on low battery (onboard decision)
SERVICE = "SERVICE"      # on the pad, battery swap in progress (SWAP_TIME)
CHARGING = SERVICE       # legacy name
EMERGENCY = "EMERGENCY"  # critical fault: failsafe controlled descent
FAILED = "FAILED"        # landed after a critical fault, powered down

# Task kinds sent by the GCS
SURVEY = "SURVEY"
RELAY = "RELAY"
HOLD = "HOLD"
HOME = "HOME"
SEARCH = "SEARCH"        # sweep a lane of the area (task id = ("S", lane, n_lanes))

N_CHUNKS = math.ceil(C.SURVEY_DATA_MB * 1e6 / C.CHUNK_BYTES)


def clamp_to_fence(x, y, margin=C.FENCE_MARGIN):
    """Nearest point inside the geofence (shrunk by margin). The fence is GEOFENCE, or the union of
    FENCE_RECTS (organisers 30 Nov: forest + corridor + GCS apron)."""
    best = None
    for xmin, xmax, ymin, ymax in (C.FENCE_RECTS or [C.GEOFENCE]):
        mx, my = min(margin, (xmax - xmin) / 2.0), min(margin, (ymax - ymin) / 2.0)
        cx, cy = min(max(x, xmin + mx), xmax - mx), min(max(y, ymin + my), ymax - my)
        d = (cx - x) ** 2 + (cy - y) ** 2
        if best is None or d < best[0]:
            best = (d, cx, cy)
    return best[1], best[2]


def in_fence(x, y, tol=1e-6):
    return any(xmin - tol <= x <= xmax + tol and ymin - tol <= y <= ymax + tol
               for xmin, xmax, ymin, ymax in (C.FENCE_RECTS or [C.GEOFENCE]))


def lane_waypoints(lane, n_lanes, alt):
    """Lawnmower waypoints for one lane (a vertical strip of the area).

    The strip is split into passes spaced by the camera footprint width at
    this altitude (x SWATH_OVERLAP), so a flown pass sees every point of the
    strip. Passes run north-south and alternate direction (boustrophedon).
    """
    xmin, xmax, ymin, ymax = C.SEARCH_AREA
    m = C.FENCE_MARGIN
    x0, x1, y0, y1 = xmin + m, xmax - m, ymin + m, ymax - m
    l0, l1 = lane if isinstance(lane, tuple) else (lane, lane)   # a span of strips (gcs STABLE_LANES)
    w = (x1 - x0) / n_lanes * (l1 - l0 + 1)
    lx0 = x0 + l0 * (x1 - x0) / n_lanes
    swath = 2.0 * alt * math.tan(math.radians(C.CAMERA_HFOV_DEG) / 2.0) * C.SWATH_OVERLAP
    passes = max(1, math.ceil(w / swath))
    wps, up = [], True
    for k in range(passes):
        x = lx0 + w * (k + 0.5) / passes
        wps += [(x, y0), (x, y1)] if up else [(x, y1), (x, y0)]
        up = not up
    return wps


def _ray_length(ang):
    """Distance from the GCS to the edge of the search area along direction `ang`
    (inside the margin). Valid for a GCS inside or on the edge of the area."""
    xmin, xmax, ymin, ymax = C.SEARCH_AREA
    m = C.FENCE_MARGIN
    gx, gy, _ = C.GCS_POS
    dx, dy = math.cos(ang), math.sin(ang)
    best = math.inf
    if dx > 1e-9:
        best = min(best, (xmax - m - gx) / dx)
    elif dx < -1e-9:
        best = min(best, (xmin + m - gx) / dx)
    if dy > 1e-9:
        best = min(best, (ymax - m - gy) / dy)
    elif dy < -1e-9:
        best = min(best, (ymin + m - gy) / dy)
    return max(0.0, best)


def arm_sector():
    """Angular sector (radians, a0 < a1) the wiper arm sweeps: the largest arc of
    directions along which the area extends far enough from the GCS to hold the
    first rank (rays that leave the area almost at once are skipped). A GCS well
    inside the area gets the full circle."""
    need = C.ARM_R0 + C.ARM_MIN_SPACING
    ok = [_ray_length(math.radians(d)) >= need for d in range(360)]
    if all(ok):
        return 0.0, 2.0 * math.pi
    if not any(ok):
        return 0.0, math.pi
    start = next(d for d in range(360) if not ok[d - 1] and ok[d])      # first valid after an invalid
    length = 0
    while ok[(start + length) % 360]:
        length += 1
    return math.radians(start), math.radians(start + length - 1)


def arm_passes():
    """How many interleaved radial passes cover a rank's band: one if the camera
    footprint of the lowest rank (x SWATH_OVERLAP) spans the rank spacing.
    With ARM_SINGLE_PASS a single pass is always used: the innermost ranks (lowest
    altitude, narrowest swath, smallest ring area) then leave thin gaps, in exchange
    for a sweep twice as fast."""
    if C.ARM_SINGLE_PASS:
        return 1
    w = 2.0 * C.BASE_ALT * math.tan(math.radians(C.CAMERA_HFOV_DEG) / 2.0) * C.SWATH_OVERLAP
    return max(1, math.ceil(C.ARM_SPACING / w - 1e-9))


def _arm_shift(k):
    """Radial offset for sweep k: the passes are spread evenly across the band."""
    m = arm_passes()
    j = k % m
    return -C.ARM_SPACING / 2.0 + (j + 0.5) * C.ARM_SPACING / m


def arm_period(n_ranks):
    """Seconds for one sweep of the sector by the outermost of `n_ranks` UAVs at
    ARM_SPEED_FRAC of cruise speed (inner ranks move slower, in proportion)."""
    a0, a1 = arm_sector()
    r_out = C.ARM_R0 + (n_ranks - 1) * C.ARM_SPACING + C.ARM_SPACING / 2.0
    return (a1 - a0) * r_out / (C.ARM_SPEED_FRAC * C.CRUISE_SPEED)


def arm_spacing(n_ranks):
    """Rank spacing for a chain of n_ranks UAVs. The design spacing (ARM_SPACING)
    is the smallest that reaches the far corner with the full fleet. When UAVs
    are lost the chain stretches, up to ARM_SPACING_MAX (still inside the radio
    range), so it keeps reaching the corners with fewer UAVs."""
    if n_ranks <= 1:
        return C.ARM_SPACING
    xmin, xmax, ymin, ymax = C.SEARCH_AREA
    m = C.FENCE_MARGIN
    gx, gy, _ = C.GCS_POS
    far = max(math.hypot(x - gx, y - gy) for x in (xmin + m, xmax - m) for y in (ymin + m, ymax - m))
    fp = C.MAX_DETECT_ALT * math.tan(math.radians(C.CAMERA_HFOV_DEG) / 2.0)
    need = (far - C.ARM_R0 - fp) / (n_ranks - 1) + 1.0
    return min(C.ARM_SPACING_MAX, max(C.ARM_SPACING, need))


def arm_target(rank, n_ranks, t):
    """Position of chain rank `rank` (0 = nearest the GCS) at time t.

    All ranks lie on one ray from the GCS, ARM_SPACING apart (inside the radio
    range), and the ray swings across the sector like a windscreen wiper, so
    the chain stays connected by construction. Successive sweeps alternate
    direction and radial offset (see arm_passes). Where the ray runs out of
    area, the outer ranks close up (never closer than ARM_MIN_SPACING) instead
    of piling onto the fence. The time reference is shared (GPS clock, Q29)."""
    a0, a1 = arm_sector()
    span = a1 - a0
    period = arm_period(C.NUM_UAVS)          # fixed: a change of chain length must not move the arm
    k = int(t // period)
    u = (t - k * period) / period
    ang = a0 + span * (u if k % 2 == 0 else 1.0 - u)
    r = C.ARM_R0 + rank * arm_spacing(n_ranks) + _arm_shift(k)
    r_max = _ray_length(ang)
    r = min(r, r_max - (n_ranks - 1 - rank) * C.ARM_MIN_SPACING)
    r = max(r, 0.0)
    gx, gy, _ = C.GCS_POS
    return clamp_to_fence(gx + r * math.cos(ang), gy + r * math.sin(ang))


def pad_position(uav_id):
    if C.PAD_LIST:                               # pads read from the run manifest (Gazebo client)
        x, y = C.PAD_LIST[uav_id - 1]
        return (x, y, C.PAD_Z)
    if C.PADS:                                   # the organisers' apron: rows of PADS_PER_ROW, north-south,
        px, py0, step = C.PADS                   # further rows `step` m west (manifest of an 8-drone run)
        row, col = divmod(uav_id - 1, C.PADS_PER_ROW)
        return (px - row * step, py0 + col * step, C.PAD_Z)
    gx, gy, _ = C.GCS_POS
    # Row of pads just north-east of the GCS building.
    return (gx + 10.0 + (uav_id - 1) * C.PAD_SPACING, gy + 12.0, C.PAD_Z)


def holding_point(uav_id):
    """Where a returning UAV waits while another UAV uses the apron: odd ids to
    the north, even ids to the south, R_SAFE + 5 m apart along a line that leads
    away from the pads, so the next UAV cleared to land never passes another."""
    px, py0, step = C.PADS
    n_side = (uav_id - 1) // 2
    side = 1.0 if uav_id % 2 else -1.0
    edge = py0 + (min(C.NUM_UAVS, C.PADS_PER_ROW) - 1) * step if side > 0 else py0
    r = (C.R_SAFE or 20.0) + 10.0
    return (px + 16.0, edge + side * (1.7 * r + n_side * r))


def mule_slot(uav_id):
    """Contact point for a UAV carrying a report back: in radio range of the GCS,
    clear of the pads. Without MULE_SLOTS, the GCS itself (Stage 1 behaviour)."""
    if C.MULE_SLOTS:
        return C.MULE_SLOTS[(uav_id - 1) % len(C.MULE_SLOTS)]
    return (C.GCS_POS[0] + 8.0, C.GCS_POS[1] + 8.0)


def energy_to_home_from(uav_id, x, y, z):
    """Battery % to fly from (x, y, z) to the pad and land, plus the reserve.
    Used onboard and by the GCS (with the last position it heard)."""
    px, py, _ = pad_position(uav_id)
    t = math.hypot(x - px, y - py) / C.CRUISE_SPEED + z / C.CLIMB_SPEED
    return t * C.DRAIN_CRUISE + C.RESERVE


def energy_for_slot(uav_id, pos, slot_xy, cruise_alt):
    """Battery % a UAV at `pos` needs to take a slot: transit + on-station
    budget + return from the slot + reserve (the GCS assignment constraint)."""
    climb = max(0.0, cruise_alt - pos[2]) / C.CLIMB_SPEED
    transit = math.hypot(slot_xy[0] - pos[0], slot_xy[1] - pos[1]) / C.CRUISE_SPEED
    e = (climb + transit) * C.DRAIN_CRUISE + C.ON_STATION_BUDGET * C.DRAIN_HOVER
    return e + energy_to_home_from(uav_id, slot_xy[0], slot_xy[1], cruise_alt)


class Uav:
    def __init__(self, uav_id, battery=100.0):
        self.id = uav_id
        self.pos = list(pad_position(uav_id))
        self.cruise_alt = C.BASE_ALT + (uav_id - 1) * C.ALT_STEP
        self.battery = battery
        self.status = SERVICE if battery < C.READY_LEVEL else READY
        self.service_left = C.SWAP_TIME if self.status == SERVICE else 0.0
        self.radio_ok = True
        self.task = (HOLD, None, None)       # (kind, (x, y), poi_id)
        self.forwarding = True               # False while the GCS drains this relay
        self.last_heard_gcs = 0.0            # sim time of the last packet FROM the GCS
        self.survey_timer = 0.0
        self.data = set()                    # PoIs surveyed, not yet confirmed by a GCS command
        self.acked = {}                      # PoI -> set of chunk indices acked end to end
        self.outstanding = {}                # chunk key -> sim time sent (awaiting ack)
        self.detections = {}                 # PoI -> persons found onboard (set by perception)
        self.surveyed = set()                # PoIs this UAV has ever surveyed
        self.mule = False                    # carrying imagery back until it is acked
        self.hb_seq = 0
        self.cmd_seq = 0                     # last command applied
        self.cmd_stale = 0                   # commands discarded: older seq / duplicate
        self.cmd_expired = 0                 # commands discarded: past their expiry
        self.avoid = (0.0, 0.0)              # repulsion from nearby UAVs, set by the sim
        self.hold_vertical = False           # pause climb/descent, set by the sim
        self.clear_of = []                   # (x, y) of nearby climbing/descending UAVs, set by the sim
        self.back_off = False                # reverse vertical motion to restore separation, set by the sim
        self.vdir = 0.0
        self.moving = False
        self.depleted = False
        self.keepout = []                    # (x, y) of failsafe descents heard nearby, set by the sim
        self.mesh_tasks = []                 # task kinds heard from UAVs in radio reach (beacons), set by the sim
        self.cmd_rx = 0                      # command packets applied (all via the network)
        self.heading = math.pi / 2           # direction of travel (ENU angle), orients the camera footprint
        self.det = {}                        # target id -> {"t", "x", "y", "next"}: detections made onboard
        self.det_acked = set()               # target ids the GCS confirmed (via a command's delivered set)
        self.sw_idx = None                   # next waypoint of the current search lane
        self.landings = []                   # (t, battery %) at each pad landing
        self.apron_ok = True                 # cleared by the GCS to take off / land (APRON_CONTROL), set by the sim
        self.sep_from = []                   # (x, y) of UAVs inside R_SAFE + margin: don't close in, set by the sim
        self.neighbours = set()              # UAV ids in direct radio reach (beacons), set by the sim
        self.shadow_report = None            # (task id, "met" | "not_met", owner, s swept, t on strip) after a shadow
        self._shadow_on = None               # time this UAV first reached the strip it shadows
        self.book = None                     # (t, {uid: search task}) newest GCS strip book heard (SPAN_GOSSIP)
        self.task_t = -1.0                   # send time of the newest GCS command applied
        self.if_lost = None                  # [(t, owner, task)]: take owner's strips at t if no newer command (IF_LOST)
        self.log = None                      # callable(msg), injected by the sim
        self.ground = lambda x, y: 0.0       # terrain height, injected by the sim

    # ------------------------------------------------------------------ helpers
    @property
    def airborne(self):
        return self.status in (ACTIVE, RTH, EMERGENCY)

    def _say(self, msg):
        if self.log:
            self.log(f"UAV{self.id}: {msg}")

    def energy_to_home(self):
        """Battery % needed to fly home and land from here, plus reserve."""
        return energy_to_home_from(self.id, *self.pos)

    def heartbeat(self, hops, parent):
        """Telemetry packet: only what this UAV itself knows."""
        self.hb_seq += 1
        return {"id": self.id, "seq": self.hb_seq, "pos": tuple(self.pos),
                "battery": self.battery, "status": self.status, "data": set(self.data),
                "task": self.task, "hops": hops, "parent": parent,
                "cmd_seq": self.cmd_seq, "forwarding": self.forwarding,
                "shadow_report": self.shadow_report}

    # ------------------------------------------------------------ imagery
    def unacked(self, pid):
        return N_CHUNKS - len(self.acked.get(pid, ()))

    def next_chunk(self):
        """(PoI, chunks not yet acked) of the imagery still to deliver, or None."""
        for pid in sorted(self.data):
            left = self.unacked(pid)
            if left > 0:
                return pid, left
        return None

    def chunks_to_send(self, now):
        """Chunks to put on the air now: RTO expiries first (retransmissions),
        then new chunks while the window has room. -> [(key, retransmit)]"""
        out = []
        for key, t in list(self.outstanding.items()):
            if now - t >= C.CHUNK_RTO:
                self.outstanding[key] = now
                out.append((key, True))
        for pid in sorted(self.data):
            acked = self.acked.setdefault(pid, set())
            for idx in range(N_CHUNKS):
                if len(self.outstanding) >= C.DATA_WINDOW:
                    return out
                key = (self.id, pid, idx)
                if idx in acked or key in self.outstanding:
                    continue
                self.outstanding[key] = now
                out.append((key, False))
        return out

    def on_chunk_ack(self, key, now):
        """End-to-end ack from the GCS: proves contact, frees the window."""
        self.last_heard_gcs = now
        self.outstanding.pop(key, None)
        self.acked.setdefault(key[1], set()).add(key[2])

    # ----------------------------------------------------------- commands
    def receive_command(self, cmd, now):
        """Apply a command packet if it is newer than the last one applied
        and not past its expiry. Returns True if applied."""
        if now > cmd["expiry"]:
            self.cmd_expired += 1
            return False
        if cmd["seq"] <= self.cmd_seq:
            self.cmd_stale += 1
            return False
        self.cmd_seq = cmd["seq"]
        self.cmd_rx += 1
        self.last_heard_gcs = now
        self.task_t = cmd.get("t_sent", now)
        self.if_lost = cmd.get("if_lost")
        bk = cmd.get("book")
        if bk is not None and (self.book is None or bk[0] > self.book[0]):
            self.book = bk
        self.data -= cmd["delivered"]
        self.det_acked |= cmd["delivered"] & self.det.keys()   # GCS has these targets
        self.forwarding = not cmd.get("drain", False)
        rel = cmd.get("relieves")              # the searcher this UAV has taken the strips of
        if rel is not None and rel != getattr(self, "relieves", None):
            self.relief_pending = now          # until the handshake: sweep against the owner's circulation
        self.relieves = rel
        task = cmd["task"]
        if (task is not None and self.shadow_report is not None and task[0] == SEARCH
                and task[2] == self.shadow_report[0]):
            task = None                       # the shadow it already finished and reported (stale resend)
        elif task is not None and task[0] == SEARCH and self.shadow_report is not None:
            self.shadow_report = None         # a new search task: the old report has been delivered
        if task is not None and task != self.task:
            if task[0] != HOME:
                self.relieved_home = False
            if task[0] == SEARCH and len(task[2]) >= 5:
                self.relief_pending = now          # a shadow seeks its owner the same way as a relief
            self.survey_timer = 0.0
            self.task = task
            self.sw_idx = None                # pick the nearest waypoint of the new lane
        return True

    def adopt_book(self, src, now):
        """SPAN_GOSSIP: a plain searcher out of GCS contact whose strips the GCS has
        changed since its last command (a lost neighbour's strips merged in) takes the
        new span from a strip book another UAV carried out from the GCS."""
        bk = self.book
        if (bk is None or bk[0] <= self.task_t or self.status != ACTIVE or self.task[0] != SEARCH
                or self.task[2] is None or len(self.task[2]) != 3):
            return False
        new = bk[1].get(self.id)
        if new is None or new == self.task or new[0] != SEARCH or len(new[2]) != 3:
            return False
        self.task, self.task_t, self.sw_idx = new, bk[0], None
        self._say(f"new strips {new[2][1][0]}-{new[2][1][1]} from UAV{src} (GCS book of t={bk[0]:.0f}s)")
        return True

    def receive_task(self, task, delivered, now):
        """Convenience for unit tests: apply an always-fresh command."""
        return self.receive_command({"seq": self.cmd_seq + 1, "expiry": now + 1.0,
                                     "task": task, "delivered": delivered}, now)

    def fail(self, hard=False):
        """Critical fault (abstracted, e.g. a motor/ESC failure). The flight
        controller's failsafe takes over: the UAV stops its task, levels off
        and makes a controlled vertical descent where it is. No rotor-out
        dynamics are modelled.

        failsafe (hard=False): the radio keeps working, so the next heartbeat
        tells the GCS. hard=True: the fault also takes the radio down (power
        bus), so the GCS can only find out by heartbeat timeout."""
        if self.status in (ACTIVE, RTH):
            self.status = EMERGENCY
            if hard:
                self.radio_ok = False
            self._say("CRITICAL FAULT -> failsafe emergency landing"
                      + (", radio lost" if hard else ""))

    # --------------------------------------------------------------------- step
    def step(self, now, dt):
        if self.status == FAILED:
            self.moving = False
            return
        if self.status == EMERGENCY:
            floor = self.ground(self.pos[0], self.pos[1]) + C.PAD_Z
            self.pos[2] = max(floor, self.pos[2] - C.EMERGENCY_DESCENT * dt)
            self.battery = max(0.0, self.battery - C.DRAIN_HOVER * dt)
            self.moving = False
            if self.pos[2] <= floor + 1e-6:
                self.status = FAILED
                self._say("emergency landing complete, powered down")
            return

        if self.status in (READY, SERVICE):
            self._on_pad(dt)
            return

        if (self.if_lost and self.status == ACTIVE and self.task[0] == SEARCH
                and self.task[2] is not None and len(self.task[2]) == 3):
            due = [e for e in self.if_lost if now >= e[0] and self.task_t < e[0]]
            if due:
                tp, owner, task = max(due)
                self.if_lost = [e for e in self.if_lost if e[0] > tp]
                if task != self.task:
                    self.task, self.sw_idx = task, None
                    self._say(f"no word from the GCS since UAV{owner} was due home -> "
                              f"takes its strips too ({task[2][1][0]}-{task[2][1][1]}), as briefed")

        # Airborne: onboard safety checks first.
        # Battery failsafe (ArduPilot FS_BATT "Land"): if even the reserve cannot
        # get it home (e.g. a sudden cell failure), land where it is rather than
        # fly on until the battery is empty. Radio stays up: the GCS hears it.
        if (C.APRON_CONTROL and self.status in (ACTIVE, RTH)
                and self.battery < self.energy_to_home() - C.RESERVE):
            self.status = EMERGENCY
            self._say(f"battery {self.battery:.0f}% cannot reach home -> landing in place")
            return
        if (C.EARLY_SWAP_S and C.RANDOM_TARGETS and self.status == ACTIVE and self.task[0] == SEARCH
                and C.RANDOM_TARGETS[3] - C.EARLY_SWAP_S <= now < C.RANDOM_TARGETS[3]):
            # The last site appears at a known time (manual: exactly 30 min) and must be found
            # by one more sweep before the search ends. A searcher that would have to leave
            # for a battery swap in that final stretch swaps now instead, so the whole fleet
            # is on fresh batteries when the last sites appear.
            drain = max(C.DRAIN_CRUISE, C.DRAIN_HOVER)
            left = (self.battery - self.energy_to_home() - C.RTH_MARGIN) / drain
            if now + left < C.SEARCH_DURATION:
                self.status = RTH
                self._say(f"battery {self.battery:.0f}% will not last the final sweep -> early swap")
        if self.status == ACTIVE and self.battery <= self.energy_to_home() + C.RTH_MARGIN:
            self.status = RTH
            self._say(f"battery {self.battery:.0f}% -> returning home")

        target = self._keep_clear(self._choose_target(now, dt))
        self._fly_to(target, dt)

        drain = C.DRAIN_CRUISE if self.moving else C.DRAIN_HOVER
        self.battery = max(0.0, self.battery - drain * dt)
        if self.battery <= 0.0 and not self.depleted:
            self.depleted = True
            self._say("BATTERY DEPLETED")

        # Landed?
        pad = pad_position(self.id)
        if self.status == RTH and self._at(pad, 0.3) and self.pos[2] <= C.PAD_Z + 0.05:
            self.status = SERVICE
            self.service_left = C.SWAP_TIME
            self.forwarding = True
            self.landings.append((now, self.battery))
            self._say(f"landed with {self.battery:.0f}%, battery swap started")

    def _on_pad(self, dt):
        self.moving = False
        if self.status == SERVICE:
            self.service_left -= dt
            if self.service_left <= 0.0:
                self.battery = 100.0
                self.status = READY
                self._say("battery swapped, ready")
        launch = (self.status == READY and self.task[0] in (SURVEY, RELAY, SEARCH)
                  and self.battery > self.energy_to_home() + 20.0 and self.apron_ok)
        if launch:
            self.status = ACTIVE
            self._say(f"launching for {self.task[0]} {self.task[2] or ''}".rstrip())

    def _choose_target(self, now, dt):
        """Pick where to fly this step. Returns (x, y, z)."""
        pad = self._landing_target(pad_position(self.id))
        if self.status == RTH:
            return pad

        silent = now - self.last_heard_gcs
        kind, xy, poi = self.task
        slot = mule_slot(self.id)
        z_slot = self.cruise_alt
        if C.MULE_ALT is not None and math.hypot(slot[0] - self.pos[0], slot[1] - self.pos[1]) < 40.0:
            z_slot = self.ground(*slot) + C.MULE_ALT     # descend over the slot: well inside GCS radio range
        toward_gcs = (*slot, z_slot)

        # Lost-link recovery (onboard, from local knowledge only):
        #  * DATA MULE, with hysteresis: holding imagery the GCS hasn't acked
        #    and silent for LOST_LINK_WITH_DATA -> carry it back, and keep
        #    carrying it back until every chunk is acked. (Before: hearing a
        #    single command reset the silence timer and sent the UAV straight
        #    back out of range, so it dithered on the range edge; see
        #    docs/OUTAGE_LEDGER.md, cause "range-boundary dither".)
        #  * a relay that can't hear the GCS is useless where it is, so it
        #    falls back toward the GCS to rejoin the mesh;
        #  * any UAV that can still hear an orphaned relay (neighbour beacons,
        #    same fragment, no route) falls back with it, so the fragment
        #    contracts toward the GCS as one piece;
        #  * task done (surveyed, all imagery acked): out of contact -> come
        #    back; in contact -> hold where it is until re-tasked;
        #  * silent for too long -> come back regardless.
        pending = self.next_chunk() is not None or self.det_unacked()
        if (pending and silent > C.LOST_LINK_WITH_DATA and not self.mule
                and not self._defer_delivery(now, kind, slot)):
            self.mule = True
            self._say("carrying imagery back (data mule)")
        if self.mule and not pending:
            self.mule = False
            self._say("imagery acked, resuming task")
            if C.MULE_LINGER_S:
                self._linger_until = now + C.MULE_LINGER_S   # stay in GCS range briefly: it may have a new task
        if self.mule and not C.MULE_HYSTERESIS and silent <= C.LOST_LINK_WITH_DATA:
            self.mule = False            # pre-fix behaviour, kept only for before/after runs
        done = kind == SURVEY and poi in self.surveyed and not pending
        fragment_falls_back = silent > C.LOST_LINK_RELAY and any(
            k == RELAY for k in self.mesh_tasks)
        checkin = C.CHECKIN_S is not None and kind == SEARCH and silent > C.CHECKIN_S
        if now < getattr(self, "_linger_until", -1.0) and kind == SEARCH:
            return toward_gcs
        if (self.mule or checkin
                or (kind == RELAY and silent > C.LOST_LINK_RELAY)
                or fragment_falls_back
                or (done and silent > C.LOST_LINK_WITH_DATA)
                or silent > C.LOST_LINK_ABORT):
            return toward_gcs
        if done:
            return (self.pos[0], self.pos[1], self.cruise_alt)

        if kind == HOME and getattr(self, "relieved_home", False):
            # relieved with charge to spare: check in at the mule slot (in GCS radio range) and
            # listen for HOME_LISTEN_S before landing, so the GCS can give it a new priority task
            if silent < 1.5:
                self._hh = self._hh if getattr(self, "_hh", None) is not None else now
            else:
                self._hh = None
            if self._hh is None or now - self._hh < C.HOME_LISTEN_S:
                return toward_gcs
            self.relieved_home = False
        if kind == HOME:
            if self._at(pad_position(self.id), 0.5):
                self.status = RTH       # reuse the landing logic
            return pad
        if kind == SURVEY and poi not in self.surveyed:
            x, y = clamp_to_fence(*self.survey_point(xy))
            if self._at((x, y), C.SURVEY_RADIUS):
                self.survey_timer += dt
                if self.survey_timer >= C.SURVEY_TIME:
                    self.surveyed.add(poi)
                    self.data.add(poi)
                    self._say(f"surveyed {poi}")
            return (x, y, self.cruise_alt)
        if kind == SURVEY and xy is not None:
            x, y = clamp_to_fence(*self.survey_point(xy))
            return (x, y, self.cruise_alt)
        if kind == RELAY and xy is not None:
            x, y = clamp_to_fence(*xy)
            return (x, y, self.cruise_alt)
        if kind == SEARCH and C.STABLE_LANES and now >= C.SEARCH_DURATION:
            # the mission end time is part of the plan loaded before take-off (shared GPS
            # clock): a searcher out of radio range goes home on time without the recall
            self.task = (HOME, None, None)
            self._say("search time over -> returning home")
            return pad
        if kind == SEARCH:
            return self._search_target(now)
        # HOLD: stay where we are (still useful as an opportunistic relay).
        return (self.pos[0], self.pos[1], self.cruise_alt)

    def _landing_target(self, pad):
        """The pad, or this UAV's holding point while the apron is not cleared
        for it (APRON_CONTROL)."""
        if not C.APRON_CONTROL or self.apron_ok:
            return pad
        hx, hy = holding_point(self.id)
        return (hx, hy, self.cruise_alt)

    def wants_apron(self):
        """Asking the GCS for the apron: on the pad with a task to launch for, or
        airborne on the way home and close enough to need it soon."""
        if self.status == READY:
            return self.task[0] in (SURVEY, RELAY, SEARCH) and self.battery > self.energy_to_home() + 20.0
        if self.status == ACTIVE and self.pos[2] < self.cruise_alt - 0.5:
            px, py, _ = pad_position(self.id)
            if math.hypot(self.pos[0] - px, self.pos[1] - py) < 1.0:
                return True                  # still climbing out over its pad
        homing = self.status == RTH or (self.status == ACTIVE and self.task[0] == HOME)
        if homing:
            px, py, _ = pad_position(self.id)
            hx, hy = holding_point(self.id)
            reach = max(C.APRON_REQUEST_R, math.hypot(hx - px, hy - py) + 20.0)
            return math.hypot(self.pos[0] - px, self.pos[1] - py) <= reach
        return False

    def _defer_delivery(self, now, kind, slot):
        """MULE_DEFER_S: a searcher far from the GCS that holds only fresh detections keeps
        sweeping its strip and carries them back as one batch, instead of flying a round
        trip of up to 2 km for each one (a far strip was otherwise barely searched)."""
        if not C.MULE_DEFER_S or kind != SEARCH or self.next_chunk() is not None:
            return False
        if math.hypot(slot[0] - self.pos[0], slot[1] - self.pos[1]) < C.MULE_DEFER_MIN_D:
            return False
        own = [d["t"] for pid, d in self.det.items() if pid not in self.det_acked and d.get("own", True)]
        return bool(own) and now - min(own) < C.MULE_DEFER_S

    def det_unacked(self):
        """True while a detection made onboard has not been confirmed by the GCS.
        Records carried for other UAVs (gossip) never send this UAV home."""
        return any(pid not in self.det_acked and d.get("own", True) for pid, d in self.det.items())

    def _search_target(self, now):
        """Search motion. Task id ("W", rank, n) = a place in the connected
        wiper chain (position is a function of time, see arm_target).
        Task id ("S", lane, n) = the next waypoint of a lawnmower lane,
        looping forever so targets that spawn later are found on a later
        pass; progress is kept across a data-mule detour and a new lane
        starts at its nearest waypoint."""
        if self.task[2][0] == "W":
            _, rank, n_ranks = self.task[2]
            # Onboard chain repair: a UAV that has lost the GCS (a rank below it
            # failed, or the radio is down) cannot be re-ranked by the GCS, so
            # it closes up toward the GCS by one rank every ARM_REJOIN_STEP
            # seconds until it hears the GCS again. The fragment moves as one
            # piece, so spacing is preserved and the break closes.
            silent = now - self.last_heard_gcs
            if silent > C.ARM_REJOIN_S:
                rank = max(0, rank - 1 - int((silent - C.ARM_REJOIN_S) / C.ARM_REJOIN_STEP))
            x, y = arm_target(rank, n_ranks, now)
            # Altitude follows the RANK, not the UAV id: when ranks are reshuffled
            # (a neighbour fails, or a UAV returns from a battery swap) UAVs that
            # cross each other are always on layers ALT_STEP apart.
            self.cruise_alt = min(C.ALT_CEILING, C.BASE_ALT + rank * C.ALT_STEP)
            return (x, y, self.cruise_alt)
        lane, n_lanes = self.task[2][1], self.task[2][2]
        wps = lane_waypoints(lane, n_lanes, self.cruise_alt)
        if len(self.task[2]) >= 5:
            done = self._shadow_check(wps, now)
            if done is not None:
                return done
        if C.STABLE_LANES:
            return self._stalest_pass(wps, now)
        if self.sw_idx is None or self.sw_idx >= len(wps):
            self.sw_idx = min(range(len(wps)),
                              key=lambda i: math.hypot(wps[i][0] - self.pos[0],
                                                       wps[i][1] - self.pos[1]))
        if self._at(wps[self.sw_idx], 4.0):
            self.sw_idx = (self.sw_idx + 1) % len(wps)
        x, y = wps[self.sw_idx]
        return (x, y, self.cruise_alt)

    def _shadow_check(self, wps, now):
        """Bounded shadow (task id ("S", span, n, owner, until)): sweep a silent UAV's
        strips until meeting it in radio reach (it is alive: come home) or until the
        time bound (come home and report how long the strips were swept without
        meeting it, which the GCS treats as evidence it is lost). -> target or None."""
        tid = self.task[2]
        owner, until = tid[3], tid[4]
        xs = [w[0] for w in wps]
        if self._shadow_on is None and min(xs) - 40.0 <= self.pos[0] <= max(xs) + 40.0:
            self._shadow_on = now
        verdict = None
        if owner in self.neighbours:
            verdict = "met"
        elif now >= until:
            verdict = "not_met"
        if verdict is None:
            return None
        swept = 0.0 if self._shadow_on is None else now - self._shadow_on
        self.shadow_report = (tid, verdict, owner, round(swept, 1), self._shadow_on)
        self._say(f"shadow of UAV{owner}: {'met it, it is alive' if verdict == 'met' else f'not met in {swept:.0f}s of sweeping'} -> home")
        self._shadow_on = None
        self.task = (HOME, None, None)
        return self._landing_target(pad_position(self.id))

    def _stalest_pass(self, wps, now):
        """Fly the pass of this strip that was swept longest ago, entering it at
        its nearer end. After an interruption (a data-mule trip, a priority task,
        a battery swap) the searcher therefore goes back to the part of its strip
        it has not seen for longest, not to wherever its waypoint list had got to.
        Pass times are kept per pass x (they survive a change of span)."""
        if not hasattr(self, "_pass_seen"):
            self._pass_seen, self._lane_q, self._last_search = {}, None, now
        if now - self._last_search > 1.0:
            q0 = self._lane_q
            if C.PASS_RESUME and q0 is not None and q0[3]:
                # left the pass part-way (a mule trip): come back to where it left, not to the
                # start of the nearest unfinished pass. Without this a far searcher that finds
                # sites often restarts its nearer pass after every trip and its farther pass
                # can go unswept for 15+ min (combined seed 9: T2, never seen in 2600 s)
                self._resume = (q0[1], getattr(self, "_on_pass_at", q0[0]))
            elif C.PASS_CREDIT and q0 is not None and q0[3]:
                # left the pass part-way: credit the part swept, so the next pick is the other
                # pass instead of this one's start again (combined seed 9: a far searcher that
                # found a site on the first stretch of its nearer pass after every mule trip
                # never flew its other pass, and T2 there went unseen for 1000 s)
                ln = math.dist(q0[0], q0[1]) or 1.0
                f = min(1.0, math.dist(q0[0], getattr(self, "_on_pass_at", q0[0])) / ln)
                key = round(q0[1][0])
                old = max(0.0, self._pass_seen.get(key, -1.0))
                self._pass_seen[key] = old + f * (self._last_search - old)
            self._lane_q = None                  # back from an interruption: re-pick the stalest pass
        self._last_search = now
        passes = [(wps[i], wps[i + 1]) for i in range(0, len(wps), 2)]
        ends = [p[0] for p in passes] + [p[1] for p in passes]
        q = self._lane_q
        if q is None or q[2] != self.task[2] or (q[1] if C.PASS_RESUME else q[0]) not in ends:
            r = getattr(self, "_resume", None)
            self._resume = None
            if r is not None and r[0] in ends:
                ex = r[0]
                q = self._lane_q = [(ex[0], r[1][1]), ex, self.task[2], False]
                return self._stalest_pass_step(q, wps, now)
            k = min(range(len(passes)),
                    key=lambda k: (self._pass_seen.get(round(passes[k][0][0]), -1.0),
                                   abs(passes[k][0][0] - self.pos[0])))
            a, b = passes[k]
            if C.PASS_CIRCULATION and len(passes) % 2 == 0:
                # even pass count: every searcher flies its passes in their listed direction, so
                # it circulates its strip one way; a UAV sent to relieve it circulates the other
                # way until they meet, which then takes at most about half a lap
                rp = getattr(self, "relief_pending", None)
                if rp is not None and now - rp > C.RELIEF_SEEK_S:
                    self.relief_pending = rp = None
                if rp is not None:
                    a, b = b, a
            elif math.hypot(b[0] - self.pos[0], b[1] - self.pos[1]) < math.hypot(a[0] - self.pos[0], a[1] - self.pos[1]):
                a, b = b, a
            q = self._lane_q = [a, b, self.task[2], False]      # entry, exit, task id, on the pass
        return self._stalest_pass_step(q, wps, now)

    def _stalest_pass_step(self, q, wps, now):
        if not q[3] and self._at(q[0], 4.0):
            q[3] = True                                          # entered: now sweep to the exit
        if q[3] and self._at(q[1], 4.0):
            self._pass_seen[round(q[1][0])] = now
            self._lane_q = None
            return self._stalest_pass(wps, now)
        if q[3]:
            self._on_pass_at = (self.pos[0], self.pos[1])
        x, y = q[1] if q[3] else q[0]
        return (x, y, self.cruise_alt)

    def _keep_clear(self, target):
        """Never aim into the descent column of a UAV in a failsafe landing
        (heard in its beacon): hold at the edge of the keep-out instead."""
        tx, ty, tz = target
        for k in self.keepout:
            ex, ey = k[0], k[1]
            d = math.hypot(tx - ex, ty - ey)
            if d < C.EMERGENCY_KEEPOUT + 5.0:
                if C.KEEP_LAND and len(k) > 2 and self.pos[2] < k[2]:
                    # the falling UAV is above: never climb toward it (diverting from low
                    # altitude means climbing to the cruise layer first). Nearly down on our own
                    # pad: finish landing, on the ground we are out of its way. Else hold here.
                    # (R_COMM 40, 12 m/s, combined 44: a landing UAV climbed past a failsafe
                    # descent 11 m away.)
                    px, py, _ = pad_position(self.id)
                    if self.status == RTH and math.hypot(self.pos[0] - px, self.pos[1] - py) < 3.0:
                        return target
                    return (self.pos[0], self.pos[1], self.pos[2])
                if d < 1e-3:
                    ux, uy = self.pos[0] - ex, self.pos[1] - ey
                    n = math.hypot(ux, uy) or 1.0
                    ux, uy = (ux / n, uy / n) if n > 1e-3 else (1.0, 0.0)
                else:
                    ux, uy = (tx - ex) / d, (ty - ey) / d
                r = C.EMERGENCY_KEEPOUT + 5.0
                tx, ty = ex + ux * r, ey + uy * r
        return (tx, ty, tz)

    def survey_point(self, poi_xy):
        """Hover point for surveying a PoI: set back from it toward the GCS so
        the gimbal camera sees the site obliquely (people are far easier to
        detect from 50-60 deg than straight down) and the hover sits a little
        closer to the relay network."""
        px, py = poi_xy
        gx, gy, _ = C.GCS_POS
        d = math.hypot(gx - px, gy - py) or 1.0
        s = C.SURVEY_STANDOFF * self.cruise_alt
        return (px + (gx - px) / d * s, py + (gy - py) / d * s)

    def _at(self, xy, tol):
        return math.hypot(self.pos[0] - xy[0], self.pos[1] - xy[1]) <= tol

    def _fly_to(self, target, dt):
        """Kinematic flight: climb to the cruise layer, transit, then descend.

        Horizontal and vertical legs are separated so UAVs only change
        altitude directly above their own pad or target, which keeps the
        altitude layers clean.
        """
        tx, ty, tz = target
        dx, dy = tx - self.pos[0], ty - self.pos[1]
        dh = math.hypot(dx, dy)
        start = tuple(self.pos)

        if dh > 0.5 and abs(self.pos[2] - self.cruise_alt) > 0.5:
            # Get to our layer before moving sideways.
            tz_now = self.cruise_alt
            dh_step = 0.0
        else:
            tz_now = tz if dh <= 0.5 else self.cruise_alt
            dh_step = min(dh, C.CRUISE_SPEED * dt)

        if dh > 1e-6 and dh_step > 0:
            nx = self.pos[0] + dx / dh * dh_step
            ny = self.pos[1] + dy / dh * dh_step
            # Don't close in horizontally on a UAV that is changing altitude
            # through our layer (moving away from it is fine).
            closing = any(math.hypot(nx - cx, ny - cy) < math.hypot(self.pos[0] - cx,
                                                                      self.pos[1] - cy)
                          for cx, cy in self.clear_of + self.sep_from)
            if not closing:
                self.pos[0], self.pos[1] = nx, ny
        # Collision-avoidance nudge (normally zero thanks to altitude layers).
        ax, ay = self.avoid[0] * dt, self.avoid[1] * dt
        guard = (self.sep_from if C.AVOID_GUARD == 1 else
                 getattr(self, "sep_close", []) if C.AVOID_GUARD == 2 else [])
        if guard:
            # the pushes from several neighbours add up; their sum must not close in on any UAV
            # inside R_SAFE + margin (crowd at the GCS, R_COMM 40 combined seed 44: one UAV pinned at
            # the geofence, another pushed onto it by its other neighbours, 18.9 m)
            for _ in range(2):
                for cx, cy in guard:
                    px, py = cx - self.pos[0], cy - self.pos[1]
                    pp = px * px + py * py
                    dot = ax * px + ay * py
                    if pp > 1e-6 and dot > 0.0:
                        ax, ay = ax - dot / pp * px, ay - dot / pp * py
        self.pos[0] += ax
        self.pos[1] += ay

        self.vdir = tz_now - self.pos[2]     # intended vertical direction (for yielding)
        dz = 0.0 if self.hold_vertical else self.vdir
        if self.back_off and abs(self.vdir) > 0.5:
            dz = -math.copysign(C.CLIMB_SPEED * dt, self.vdir)
        self.pos[2] += max(-C.CLIMB_SPEED * dt, min(C.CLIMB_SPEED * dt, dz))
        self.pos[2] = min(self.pos[2], C.ALT_CEILING)

        # Hard geofence guard (margin 0: the fence itself).
        self.pos[0], self.pos[1] = clamp_to_fence(self.pos[0], self.pos[1], 0.0)

        moved = math.dist(start, self.pos)
        if math.hypot(self.pos[0] - start[0], self.pos[1] - start[1]) > 1e-3:
            self.heading = math.atan2(self.pos[1] - start[1], self.pos[0] - start[0])
        self.moving = moved > 0.2 * C.CRUISE_SPEED * dt
