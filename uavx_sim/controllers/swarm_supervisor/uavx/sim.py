"""Swarm simulation core: runs identically inside Webots and headless.

The Webots controller calls SwarmSim.step() once per basicTimeStep and only
mirrors the resulting state into the 3D scene. tools/run_headless.py and
tools/evaluate.py drive the same class without Webots.

Who knows what. This class is the *simulator*: it holds the true state of
every UAV and the radio graph and uses it for physics, the channel and (via
metrics.Metrics, the evaluator) for scoring. The decision-makers never see
that truth:
  * the GCS (gcs.py) only receives heartbeats and imagery chunks that
    crossed the channel (comms.Channel: routed hop by hop, queued, lossy,
    airtime-limited, expiring);
  * each UAV (agent.py) only uses its own sensors, command packets and
    chunk acks that crossed the channel the other way, and neighbour beacons.
All GCS <-> UAV traffic goes through self.channel; tests/test_information_flow.py
checks this, including negative tests that a deliberate bypass is caught.
Fault injection only changes the faulted UAV (and the observer's event
log); it never informs the GCS or other UAVs directly.
"""

import csv
import json
import math
import os
import random

from . import agent as A
from . import config as C
from .comms import GCS_ID, Channel, Network
from .gcs import GroundStation, SearchStation
from .metrics import Metrics


class SwarmSim:
    def __init__(self, scenario=True, seed=C.SEED, log=print, ground=None,
                 pois=None, script=None, batteries=None, gcs_cls=None, radio=None):
        self.t = 0.0
        self.seed = seed
        self._print = log
        self.events = []                     # (t, message): observer + GCS log
        self.rng = random.Random(seed)
        self.net = Network(seed=seed + 1, ground=ground, profile=radio)
        self.channel = Channel(self.net, seed=seed + 1)
        if gcs_cls is None:
            gcs_cls = SearchStation if C.SEARCH else GroundStation
        # Stage 2 (search): the GCS starts with NO sites; targets are hidden truth.
        self.gcs = gcs_cls(pois or ([] if C.SEARCH else C.POIS), self.log)
        # Hidden-target truth (observer only): never read by the GCS or the UAVs.
        targets = self._random_targets(seed) if C.RANDOM_TARGETS else C.HIDDEN_TARGETS
        self.search = {t[0]: {"x": t[1], "y": t[2], "prio": t[3], "spawn": t[4], "t_detect": None,
                              "uav": None, "err": None} for t in targets}
        self._drng = random.Random(seed * 7919 + 13)    # detection noise, own stream
        self._det_clock = 0.0
        self.cover = {}                          # 10 m cell -> last time a camera footprint covered it
        self.uavs = []
        for i in range(1, C.NUM_UAVS + 1):
            u = A.Uav(i, (batteries or C.INITIAL_BATTERY)[i - 1])
            u.log = self.log
            if ground:
                u.ground = ground
            self.uavs.append(u)
        self.scenario = sorted(script if script is not None else C.SCENARIO,
                               key=lambda e: e[0]) if scenario else []
        self.radio_restore = {}              # uav_id -> time radio comes back
        self.gcs_down_until = -1.0           # GCS radio blackout ends at this time
        self.ber_restore = []                # (time, value) scheduled channel-quality restores
        self.apron_owner = None              # UAV cleared to take off / land (APRON_CONTROL)
        self.gossip_log = []                 # (t, record, from, to) detection records handed over
        self.apron_grants = []               # (t, uav, "launch" | "land" | "revoke")
        self._apron_prog = None              # (owner, closest 3-D distance to its pad so far, when) (APRON_FIX)
        self._apron_bar = {}                 # uav -> no landing clearance before this time (APRON_FIX)
        # Stagger periodic traffic so packets aren't all in the same step.
        self.next_hb = {u.id: 0.1 * u.id for u in self.uavs}
        self.next_cmd = {u.id: 0.05 + 0.1 * u.id for u in self.uavs}
        self.next_thumb = {u.id: 0.37 * u.id for u in self.uavs}
        self.thumb_rx = {}                   # uav -> generation time of the newest thumbnail at GCS
        self.via_net = {"hb": 0, "cmd": 0, "chunk": 0, "ack": 0, "thumb": 0, "det": 0}
        self.done = False
        self.end_reason = None
        self.landed_time = None
        self.survey_done = {}                # pid -> (t, uav) when survey completed (truth)
        self.faults = []                     # public fault list (dicts) for UI / narrator
        self.metrics = Metrics(self)
        self.timeline = []
        self._next_timeline = 0.0
        self.control = None                  # optional control.ControlPanel, polled each step

    # ------------------------------------------------------------------ utils
    def log(self, msg):
        self.events.append((self.t, msg))
        self._print(f"[t={self.t:6.1f}s] {msg}")

    def uav(self, uid):
        return self.uavs[uid - 1]

    def positions(self):
        pos = {GCS_ID: C.GCS_POS}
        for u in self.uavs:
            pos[u.id] = tuple(u.pos)
        return pos

    def roles(self):
        """Display role per UAV (simulator truth), for the 3D status lights."""
        fwd = self.net.forwarders()
        out = {}
        for u in self.uavs:
            if u.status == A.FAILED:
                r = "FAILED"
            elif u.status == A.EMERGENCY:
                r = "EMERGENCY"
            elif not u.radio_ok:
                r = "RADIO DOWN"
            elif u.status in (A.RTH, A.SERVICE, A.READY):
                r = u.status
            elif u.task[0] == A.HOME:
                r = "RECALLED"
            elif u.mule:
                r = "DATA MULE"
            elif u.task[0] == A.RELAY and str(u.task[2]).startswith("BKP"):
                r = "BACKUP"
            else:
                r = u.task[0]
            if u.id in fwd and r not in ("FAILED", "RADIO DOWN", "EMERGENCY"):
                r += "+FWD"
            out[u.id] = r
        return out

    # ------------------------------------------------------ fault injection
    def _descendants(self, uid):
        count = 0
        for n in self.net.parent:
            p = self.net.parent.get(n)
            while p is not None and p != GCS_ID:
                if p == uid:
                    count += 1
                    break
                p = self.net.parent.get(p)
        return count

    def inject_failure(self, uid=None, hard=False):
        alive = [u for u in self.uavs if u.status == A.ACTIVE]
        if not alive:
            return None
        if uid is None:
            # Worst case: the relay carrying the most downstream traffic.
            uid = max(alive, key=lambda u: (self._descendants(u.id),
                                            self.net.hops.get(u.id, 0))).id
        deps = self._descendants(uid)
        self.metrics.add_fault("uav_failure", uid, temporary=False, hard=hard, dependants=deps)
        self.faults.append({"type": "uav_failure", "uav": uid, "t": self.t, "hard": hard,
                            "dependants": deps})
        self.uav(uid).fail(hard=hard)
        self.log(f"FAULT: UAV{uid} critical fault{' + radio loss' if hard else ''} "
                 f"(was relaying for {deps} UAV(s))")
        return uid

    def set_ber(self, value):
        """Operator channel-degradation slider, 0..1 (see comms.Network.ber)."""
        value = min(1.0, max(0.0, float(value)))
        if value != self.net.ber:
            self.net.ber = value
            self.log(f"CONTROL: channel bit-error level set to {value:.2f}")
        return value

    def power_off(self, uid, mode="full"):
        """Operator switches one UAV off mid-mission.

        mode "full":  critical fault + radio loss (the UAV descends and is dead);
        mode "radio": only the radio is switched off, the UAV carries on its
                      task autonomously (it still follows its onboard
                      lost-link rules) until `clear_faults` / panel restore.
        Returns the uav id, or None if it was not active.
        """
        u = self.uav(uid)
        if u.status != A.ACTIVE:
            return None
        if mode == "radio":
            return self.inject_radio_outage(1e9, uid)
        return self.inject_failure(uid, hard=True)

    def inject_radio_outage(self, duration=15.0, uid=None):
        cands = [u for u in self.uavs if u.status == A.ACTIVE and u.radio_ok]
        if not cands:
            return None
        if uid is None:
            uid = max(cands, key=lambda u: (self.net.hops.get(u.id, 0),
                                            self._descendants(u.id))).id
        self.metrics.add_fault("comm_outage", uid, temporary=True, duration=duration,
                               dependants=self._descendants(uid))
        self.faults.append({"type": "comm_outage", "uav": uid, "t": self.t, "duration": duration})
        self.uav(uid).radio_ok = False
        self.radio_restore[uid] = self.t + duration
        self.log(f"FAULT: UAV{uid} radio outage for {duration:.0f}s")
        return uid

    def inject_battery_sag(self, amount=45.0, uid=None):
        """Energy-availability fault: the relay nearest the GCS that carries
        the most traffic suddenly loses `amount` % of usable charge."""
        cands = [u for u in self.uavs if u.status == A.ACTIVE and u.task[0] == A.RELAY]
        if not cands:
            cands = [u for u in self.uavs if u.status == A.ACTIVE]
        if not cands:
            return None
        if uid is None:
            uid = max(cands, key=lambda u: (self.net.hops.get(u.id) == 1,
                                            self._descendants(u.id))).id
        u = self.uav(uid)
        before = u.battery
        u.battery = max(1.0, u.battery - amount)
        self.faults.append({"type": "battery_sag", "uav": uid, "t": self.t,
                            "battery_before": round(before, 1), "battery_after": round(u.battery, 1),
                            "dependants": self._descendants(uid)})
        self.log(f"FAULT: UAV{uid} energy-availability fault {before:.0f}% -> {u.battery:.0f}% "
                 f"(relaying for {self._descendants(uid)} UAV(s))")
        return uid

    def inject_blackout(self, duration=30.0):
        """Swarm-wide communication blackout: every UAV radio goes down at once
        (e.g. wide-band jamming). UAVs carry on under their onboard rules."""
        hit = [u for u in self.uavs if u.status not in (A.FAILED,) and u.radio_ok]
        for u in hit:
            u.radio_ok = False
            self.radio_restore[u.id] = max(self.radio_restore.get(u.id, 0.0), self.t + duration)
        self.faults.append({"type": "swarm_blackout", "t": self.t, "duration": duration,
                            "uavs": [u.id for u in hit]})
        self.log(f"FAULT: swarm-wide radio blackout for {duration:.0f}s ({len(hit)} UAV(s))")

    def inject_gcs_blackout(self, duration=30.0):
        """The GCS radio goes down: no telemetry in, no commands out."""
        self.gcs_down_until = max(self.gcs_down_until, self.t + duration)
        self.faults.append({"type": "gcs_blackout", "t": self.t, "duration": duration})
        self.log(f"FAULT: GCS radio blackout for {duration:.0f}s")

    def inject_ber(self, value, duration=None):
        """Packet-loss disturbance: channel bit-error level `value` (0..1) on
        every link, restored after `duration` s (None = stays)."""
        before = self.net.ber
        self.set_ber(value)
        if duration:
            self.ber_restore.append((self.t + duration, before))
        self.faults.append({"type": "packet_loss", "t": self.t, "ber": value, "duration": duration})

    def inject_new_poi(self, poi=None):
        if poi is None:
            n = sum(1 for p in self.gcs.pois if p.startswith("H")) + 1
            xmin, xmax, ymin, ymax = C.SEARCH_AREA   # 0.8 x area: -800..800 for the 2 km area
            poi = (f"H{n}", self.rng.uniform(0.8 * xmin, 0.8 * xmax),
                   self.rng.uniform(0.8 * ymin, 0.8 * ymax), 2)
        pid, x, y, prio = poi
        self.gcs.add_poi(pid, x, y, prio, self.t)
        return pid

    def clear_faults(self):
        for u in self.uavs:
            if not u.radio_ok and u.status not in (A.EMERGENCY, A.FAILED):
                u.radio_ok = True
                self.log(f"UAV{u.id} radio restored")
        self.radio_restore.clear()

    # ------------------------------------------------------------ detection
    @staticmethod
    def _random_targets(seed):
        """A new layout per seed, like `uavsim up` (manual sections 4 and 10): a few
        targets exist at the start, the rest appear one at a time at random times,
        and the last one appears exactly at t_last."""
        n, n0, t_first, t_last = C.RANDOM_TARGETS
        rng = random.Random(seed * 104729 + 7)
        xmin, xmax, ymin, ymax = C.SEARCH_AREA
        m = C.FENCE_MARGIN
        times = [0.0] * n0 + sorted(rng.uniform(t_first, t_last) for _ in range(n - n0 - 1)) + [t_last]
        return [(f"T{i + 1}", rng.uniform(xmin + m, xmax - m), rng.uniform(ymin + m, ymax - m), 1, t)
                for i, t in enumerate(times)]

    @staticmethod
    def detect_probability(alt):
        """Per-run probability of detecting a marker in view at this height: the
        organisers' measured table when C.DETECT_CURVE is set, else a flat DETECT_P
        up to MAX_DETECT_ALT."""
        if C.DETECT_CURVE:
            pts = C.DETECT_CURVE
            if alt <= pts[0][0]:
                return pts[0][1]
            for (a0, p0), (a1, p1) in zip(pts, pts[1:]):
                if alt <= a1:
                    return p0 + (p1 - p0) * (alt - a0) / (a1 - a0)
            return pts[-1][1]
        return C.DETECT_P if alt <= C.MAX_DETECT_ALT else 0.0

    def _detect(self, now, dt):
        """Onboard marker detection (Stage 2). Simulator truth is used here
        only to decide what a camera could see; the UAV then holds its own
        noisy estimate and has to report it over the mesh.

        A UAV below MAX_DETECT_ALT sees a circle of radius alt*tan(HFOV/2)
        straight down. The detector runs at DETECT_RATE_HZ; each run on a
        spawned marker inside the footprint succeeds with DETECT_P, and the
        position estimate carries GEO_ERR_M of Gaussian error per axis.
        """
        if not self.search:
            return
        self._det_clock += dt
        period = 1.0 / C.DETECT_RATE_HZ
        if self._det_clock < period:
            return
        self._det_clock -= period
        half = math.tan(math.radians(C.CAMERA_HFOV_DEG) / 2.0)
        xmin, xmax, ymin, ymax = C.SEARCH_AREA
        for u in self.uavs:
            p_det = self.detect_probability(u.pos[2])
            if u.status not in (A.ACTIVE, A.RTH) or p_det <= 0.0:
                continue
            r = u.pos[2] * half                       # half-width across the track (image width axis)
            # observer-side coverage map: which 10 m cells has a footprint covered, and when
            for ix in range(int((u.pos[0] - r - xmin) // 10), int((u.pos[0] + r - xmin) // 10) + 1):
                for iy in range(int((u.pos[1] - r - ymin) // 10), int((u.pos[1] + r - ymin) // 10) + 1):
                    cx, cy = xmin + (ix + 0.5) * 10.0, ymin + (iy + 0.5) * 10.0
                    if (xmin <= cx <= xmax and ymin <= cy <= ymax
                            and math.hypot(cx - u.pos[0], cy - u.pos[1]) <= r):
                        self.cover[(ix, iy)] = now
            for pid, s in self.search.items():
                if now < s["spawn"] or pid in u.det:
                    continue
                # footprint = rectangle aligned with the direction of travel: image width
                # (2r) across the track, image height (2r x aspect) along it
                dx, dy = s["x"] - u.pos[0], s["y"] - u.pos[1]
                ca, sa = math.cos(u.heading), math.sin(u.heading)
                along, across = dx * ca + dy * sa, -dx * sa + dy * ca
                if abs(across) > r or abs(along) > r * C.CAMERA_ASPECT:
                    continue
                if self._drng.random() >= p_det:
                    continue
                ex, ey = self._drng.gauss(0, C.GEO_ERR_M), self._drng.gauss(0, C.GEO_ERR_M)
                u.det[pid] = {"t": now, "x": s["x"] + ex, "y": s["y"] + ey, "next": now,
                              "prio": s["prio"], "own": True, "by": u.id}      # prio: from the marker ID
                if s["t_detect"] is None:
                    s["t_detect"], s["uav"] = now, u.id
                    s["err"] = math.hypot(ex, ey)
                    self.log(f"UAV{u.id}: detected target {pid} "
                             f"({now - s['spawn']:.0f}s after it appeared)")

    # --------------------------------------------------------------- traffic
    def _generate(self, radios, now):
        ch = self.channel
        for u in self.uavs:
            if u.status == A.FAILED:
                continue
            up = u.id in radios
            if up:
                for pid, d in u.det.items():            # unacknowledged detections
                    if pid in u.det_acked or now < d["next"]:
                        continue
                    first = not d.get("sent")             # first send by THIS UAV (own or carried record)
                    d["sent"] = True
                    d["next"] = now + C.DET_RETRY_S
                    payload = {"pid": pid, "uav": d.get("by", u.id), "t": d["t"], "x": d["x"], "y": d["y"],
                               "prio": d["prio"], "via": u.id}
                    key = ("det", u.id, pid)
                    if first:
                        ch.submit("det", u.id, GCS_ID, C.DET_BYTES, now, payload, key=key)
                    else:
                        ch.retransmit("det", u.id, GCS_ID, C.DET_BYTES, now, payload, key)
            if now >= self.next_hb[u.id]:
                self.next_hb[u.id] += C.HEARTBEAT_PERIOD
                hb = u.heartbeat(self.net.hops.get(u.id), self.net.parent.get(u.id))
                uid = ch.submit("hb", u.id, GCS_ID, C.HB_BYTES, now, hb)
                if not up:
                    self._drop_radio_down(u.id, uid, now)
            if up:
                for key, retx in u.chunks_to_send(now):
                    payload = (u.id, key, u.detections.get(key[1]), None)
                    if retx:
                        ch.retransmit("data", u.id, GCS_ID, C.CHUNK_BYTES, now, payload, key)
                    else:
                        ch.submit("data", u.id, GCS_ID, C.CHUNK_BYTES, now, payload, key=key)
            if now >= self.next_thumb[u.id]:
                self.next_thumb[u.id] += C.THUMB_PERIOD
                if u.airborne:
                    uid = ch.submit("thumb", u.id, GCS_ID, C.THUMB_BYTES, now, (u.id, now))
                    if not up:
                        self._drop_radio_down(u.id, uid, now)
        for u in self.uavs:
            if now >= self.next_cmd[u.id]:
                self.next_cmd[u.id] += C.COMMAND_PERIOD
                ch.submit("cmd", GCS_ID, u.id, C.CMD_BYTES, now, self.gcs.make_command(u.id, now))

    def _drop_radio_down(self, node, uid, now):
        q = self.channel.queues[node]
        for i, p in enumerate(q):
            if p.uid == uid:
                q.pop(i)
                self.channel._finish(p, "dropped_radio_down", now)
                break

    def _dispatch(self):
        for t, p in self.channel.delivered:
            self.via_net[{"data": "chunk"}.get(p.cls, p.cls)] += 1
            if p.cls == "hb":
                self.gcs.on_heartbeat(p.payload, t)
            elif p.cls == "cmd":
                u = self.uav(p.dst)
                if u.radio_ok and u.status != A.FAILED:
                    u.receive_command(p.payload, t)
            elif p.cls == "data":
                uid, key, persons, _ = p.payload
                if self.gcs.on_chunk(uid, key, persons, p.hops_done, t):
                    self.channel.submit("ack", GCS_ID, uid, C.ACK_BYTES, t, key)
            elif p.cls == "ack":
                u = self.uav(p.dst)
                if u.radio_ok:
                    u.on_chunk_ack(p.payload, t)
            elif p.cls == "det":
                self.gcs.on_detection(p.payload, p.hops_done, t)
            elif p.cls == "thumb":
                uid, t_gen = p.payload
                self.thumb_rx[uid] = max(self.thumb_rx.get(uid, -1.0), t_gen)
        self.channel.delivered = []

    # ------------------------------------------------------------------ step
    def step(self, dt=C.DT):
        if self.done:
            return
        t0 = self.t
        self.t += dt
        now = self.t

        if self.control is not None:
            self.control.apply(self)         # operator commands from the panel

        while self.scenario and self.scenario[0][0] <= now:
            _, kind, arg = self.scenario.pop(0)
            if kind == "fail":
                arg = arg or ""
                uid = None
                if "random" in arg:
                    alive = [u.id for u in self.uavs if u.status == A.ACTIVE]
                    uid = self.rng.choice(alive) if alive else None
                elif "uav" in arg:                 # e.g. "hard-uav3": a fixed aircraft id
                    uid = int(arg.split("uav")[1])
                    if self.uav(uid).status != A.ACTIVE:
                        uid = None
                self.inject_failure(uid, hard="hard" in arg)
            elif kind == "radio":
                self.inject_radio_outage(arg or 15.0)
            elif kind == "new_poi":
                self.inject_new_poi(arg)
            elif kind == "battery_sag":
                self.inject_battery_sag(arg or 45.0)
            elif kind == "blackout":
                self.inject_blackout(arg or 30.0)
            elif kind == "gcs_blackout":
                self.inject_gcs_blackout(arg or 30.0)
            elif kind == "ber":
                value, duration = arg if isinstance(arg, (tuple, list)) else (arg, None)
                self.inject_ber(value, duration)

        for uid, when in list(self.radio_restore.items()):
            if now >= when:
                self.uav(uid).radio_ok = True
                del self.radio_restore[uid]
                self.log(f"UAV{uid} radio restored")
        for when, value in list(self.ber_restore):
            if now >= when:
                self.ber_restore.remove((when, value))
                self.set_ber(value)

        radios = {u.id for u in self.uavs if u.radio_ok and u.status != A.FAILED}
        if now >= self.gcs_down_until:
            radios.add(GCS_ID)
        no_fwd = {u.id for u in self.uavs if not u.forwarding}
        self.net.update(self.positions(), radios, no_fwd)
        self._mark_send_start(now)
        self.channel.set_radios(radios)

        self._detect(now, dt)
        self._generate(radios, now)
        self.channel.step(t0, now)
        self._dispatch()
        if hasattr(self.gcs, "own_radio"):
            self.gcs.own_radio(now, now < self.gcs_down_until)
        self.gcs.update(now)

        self._beacons()
        if C.GOSSIP:
            self._gossip(now)
        self._apron(now)
        self._collision_avoidance()
        for u in self.uavs:
            before = set(u.surveyed)
            u.step(now, dt)
            for pid in u.surveyed - before:
                self.survey_done.setdefault(pid, (now, u.id))

        self.metrics.observe(dt)
        self._timeline(now)
        self._check_end()

    def _beacons(self):
        """Neighbour beacons: each UAV learns the task kind of every UAV in its
        own mesh fragment (reachable over air-to-air links, GCS excluded), and
        whether that fragment has a route (routing table). Local radio
        information, not GCS knowledge."""
        for u in self.uavs:
            u.neighbours = {n for n in self.net.links.get(u.id, {}) if n != GCS_ID}
        comp = {}
        for u in self.uavs:
            if u.id not in self.net.links:
                u.mesh_tasks = []
                continue
            if u.id not in comp:
                seen, stack = {u.id}, [u.id]
                while stack:
                    n = stack.pop()
                    for m in self.net.links[n]:
                        if m != GCS_ID and m not in seen:
                            seen.add(m)
                            stack.append(m)
                for n in seen:
                    comp[n] = seen
            frag = comp[u.id]
            if any(self.net.connected(n) for n in frag):
                u.mesh_tasks = []
            else:
                u.mesh_tasks = [self.uav(n).task[0] for n in frag if n != u.id]

    def _gossip(self, now):
        """Store-and-forward of detection records (C.GOSSIP). Every GOSSIP_PERIOD, two
        UAVs on a live air-to-air link swap the detection records the other lacks and
        the ids the GCS has confirmed; the exchange succeeds with the link's delivery
        probability. A carried record is delivered at the carrier's next GCS contact
        and never sends the carrier home (only the finder flies back with its own).
        A record is a few hundred bytes plus a small JPEG, so its airtime is not
        charged to the shared channel (disclosed simplification)."""
        if now < getattr(self, "_next_gossip", 0.0):
            return
        self._next_gossip = now + C.GOSSIP_PERIOD
        rng = self.__dict__.setdefault("_grng", random.Random(self.seed * 31 + 5))
        live = {u.id: u for u in self.uavs if u.radio_ok and u.status not in (A.FAILED,)}
        for a in live.values():
            for bid, p_loss in self.net.links.get(a.id, {}).items():
                if bid == GCS_ID or bid not in live or bid < a.id:
                    continue
                b = live[bid]
                if rng.random() < p_loss:
                    continue
                for x, y in ((a, b), (b, a)):        # relief handshake: "your strips are mine, go home"
                    if (getattr(x, "relieves", None) == y.id and y.status == A.ACTIVE
                            and y.task[0] == A.SEARCH and x.task[0] == A.SEARCH
                            and y.task[2][:2] == x.task[2][:2]):
                        if C.RELIEVED_RETASKABLE:
                            y.task = (A.HOME, None, None)    # still ACTIVE: the GCS can re-task it on the way
                            y.relieved_home, y._hh = True, None
                        else:
                            y.status = A.RTH
                        x.relief_pending = None
                        y._say(f"relieved on its strips by UAV{x.id} -> home for a battery swap")
                if C.SPAN_GOSSIP:
                    for src, dst in ((a, b), (b, a)):
                        if src.book is not None and (dst.book is None or src.book[0] > dst.book[0]):
                            dst.book = src.book
                    for x, y in ((a, b), (b, a)):
                        if x.adopt_book(y.id, now):
                            self.__dict__.setdefault("book_adopted", []).append((round(now, 1), x.id, y.id))
                acked = a.det_acked | b.det_acked
                a.det_acked |= acked
                b.det_acked |= acked
                for src, dst in ((a, b), (b, a)):
                    for pid, d in src.det.items():
                        if pid not in dst.det and pid not in acked:
                            dst.det[pid] = dict(d, own=False, next=now, sent=False)
                            self.gossip_log.append((round(now, 1), pid, src.id, dst.id))

    def _apron(self, now):
        """GCS apron control (APRON_CONTROL): the pads are 6 m apart, closer than
        R_SAFE, so the GCS clears one UAV at a time to take off or land, like a
        tower. The GCS sees its own apron directly (short range, line of sight).
        Landings go first, nearest first; then launches, lowest id first, once no
        airborne UAV is near the pad. The others launch later or wait at their
        holding points (agent.holding_point)."""
        if not C.APRON_CONTROL:
            return
        reach = (C.R_SAFE or 20.0) + 15.0
        # APRON_FIX (new fence, 30 Nov): the apron is a 30 x 42 m dead end, so a UAV that has just
        # taken off keeps the apron until it is well clear of it (a lander cleared head-on pushed it back
        # into the fence corner: baseline seed 77), and an owner stalled at its layer by a UAV pinned
        # next to it loses the clearance for a while, so the pinned UAV can get out.
        reach_out = reach + 30.0 if C.APRON_HOLD_OUT else reach
        o = self.apron_owner
        if o is not None:
            u = self.uav(o)
            px, py, pz = A.pad_position(o)
            h = math.hypot(u.pos[0] - px, u.pos[1] - py)
            homing = u.status == A.RTH or (u.status == A.ACTIVE and u.task[0] == A.HOME)
            if (u.status in (A.FAILED, A.EMERGENCY, A.SERVICE)
                    or (u.status == A.READY and not u.wants_apron())
                    or (u.status == A.ACTIVE and not homing and h > reach_out)
                    or (homing and not u.wants_apron())):
                self.apron_owner = o = None
            elif C.APRON_FIX and homing and u.airborne:
                d = math.dist(u.pos, (px, py, pz))
                p = self._apron_prog
                if p is None or p[0] != o or d < p[1] - 1.0:
                    self._apron_prog = (o, d, now)
                elif (now - p[2] > C.APRON_STALL_S and u.pos[2] >= u.cruise_alt - 2.0
                      and any(v is not u and v.airborne
                              and math.hypot(v.pos[0] - u.pos[0], v.pos[1] - u.pos[1]) < (C.R_SAFE or 20.0) + 3.0
                              and abs(v.pos[2] - u.pos[2]) < (C.R_SAFE or 20.0) for v in self.uavs)):
                    self._apron_bar[o] = now + C.APRON_BAR_S
                    self.apron_grants.append((round(now, 1), o, "revoke"))
                    self.events.append((now, f"GCS: UAV{o} stalled over the apron next to another UAV -> "
                                             f"clearance withdrawn for {C.APRON_BAR_S:.0f}s"))
                    self.apron_owner = o = None
                    self._apron_prog = None
        if o is None:
            want = [u for u in self.uavs if u.wants_apron() and self._apron_bar.get(u.id, -1.0) <= now]
            land = sorted((u for u in want if u.airborne),
                          key=lambda u: math.dist(u.pos[:2], A.pad_position(u.id)[:2]))
            launch = []
            for u in sorted((u for u in want if u.status == A.READY), key=lambda u: u.id):
                px, py, _ = A.pad_position(u.id)
                if not any(v.airborne and v is not u
                           and math.hypot(v.pos[0] - px, v.pos[1] - py) < reach for v in self.uavs):
                    launch.append(u)
            pick = (land or launch or [None])[0]
            if pick is not None:
                self.apron_owner = pick.id
                self.apron_grants.append((round(now, 1), pick.id, "land" if pick.airborne else "launch"))
        for u in self.uavs:
            u.apron_ok = u.id == self.apron_owner

    def _collision_avoidance(self):
        """Separation assurance.

        Primary: every UAV cruises on its own altitude layer, so transits
        never conflict. A UAV climbing or descending toward another UAV's
        altitude stops short of it while they are close horizontally.
        Emergency keep-out: a UAV in a failsafe descent can't manoeuvre, so
        every other UAV below it keeps EMERGENCY_KEEPOUT metres of horizontal
        clearance from its descent column.
        Fallback: a horizontal repulsive push below MIN_SEPARATION.
        """
        falling = [e for e in self.uavs if e.status == A.EMERGENCY]
        for u in self.uavs:
            u.avoid = (0.0, 0.0)
            u.hold_vertical = False
            u.back_off = False
            u.clear_of = []
            u.sep_from = []
            u.sep_close = []                  # sep_from partners already inside R_SAFE + AVOID_GUARD_M (3-D)
            u.keepout = [(e.pos[0], e.pos[1], e.pos[2]) for e in falling if e is not u and (
                e.radio_ok and u.id in self.net.links.get(e.id, {})
                or math.dist(e.pos, u.pos) < 60.0)]
        air = [u for u in self.uavs if u.airborne and u.status != A.FAILED]
        for i, a in enumerate(air):
            for b in air[i + 1:]:
                dx, dy = a.pos[0] - b.pos[0], a.pos[1] - b.pos[1]
                h = math.hypot(dx, dy)
                dz = abs(a.pos[2] - b.pos[2])
                if h < 60.0 and dz < 12.0:
                    # Vertical yield: a UAV climbing/descending TOWARD another
                    # one's altitude stops 12 m short while it is within 60 m
                    # horizontally (~4 s warning at cruise speed), and backs
                    # off vertically if it is already inside 8 m and within
                    # 25 m. If both move toward each other, the higher id yields.
                    def toward(u, o):
                        return (u.status != A.EMERGENCY and abs(u.vdir) > 0.5
                                and u.vdir * (o.pos[2] - u.pos[2]) > 0)
                    a_moving, b_moving = toward(a, b), toward(b, a)
                    y = a if a_moving and (not b_moving or a.id > b.id) else (b if b_moving else None)
                    if y is not None:
                        y.hold_vertical = True
                        if dz < 8.0 and h < 25.0:
                            y.back_off = True
                if C.VSEP_GUARD and C.R_SAFE and h < C.R_SAFE and A.EMERGENCY not in (a.status, b.status):
                    # Vertical safety net: inside R_SAFE horizontally, a UAV climbing or descending
                    # toward another stops once they are within R_SAFE + AVOID_GUARD_M (3-D), and backs
                    # off inside R_SAFE + 0.5. The 12 m yield above assumes R_SAFE <= ~18 m layers:
                    # with R_SAFE 16, R_COMM 22 a mule arriving at cruise height over another mule at the
                    # same slot was 17.8 m above it (no hold) and descended onto it (15.7 m).
                    # It cannot act in a run that stays above R_SAFE + AVOID_GUARD_M.
                    d3 = math.dist(a.pos, b.pos)
                    if d3 < C.R_SAFE + C.AVOID_GUARD_M:
                        for y_, o_ in ((a, b), (b, a)):
                            if abs(y_.vdir) > 0.5 and y_.vdir * (o_.pos[2] - y_.pos[2]) > 0:
                                y_.hold_vertical = True
                                if d3 < C.R_SAFE + 0.5:
                                    y_.back_off = True
                if h < 25.0 and dz < 7.5:
                    # Horizontal yield: a levelled UAV doesn't close in on a
                    # UAV that is off its layer within 7.5 m of our altitude.
                    # No deadlock: that UAV either moves away vertically or
                    # backs off (above) until the gap is >= 8 m.
                    for lv, ot in ((a, b), (b, a)):
                        if (abs(lv.pos[2] - lv.cruise_alt) < 0.5
                                and abs(ot.pos[2] - ot.cruise_alt) >= 0.5
                                and ot.status != A.EMERGENCY):
                            lv.clear_of.append((ot.pos[0], ot.pos[1]))
                for e, o, sx, sy in ((a, b, -dx, -dy), (b, a, dx, dy)):
                    if (e.status == A.EMERGENCY and o.status != A.EMERGENCY
                            and h < C.EMERGENCY_KEEPOUT and o.pos[2] < e.pos[2] + 5.0):
                        ux, uy = _away(sx, sy, h, o.id)
                        push = 10.0 * (C.EMERGENCY_KEEPOUT - h) / C.EMERGENCY_KEEPOUT + 2.0
                        o.avoid = (o.avoid[0] + ux * push, o.avoid[1] + uy * push)
                if (C.EMERGENCY_SEP and C.R_SAFE and h < C.R_SAFE + 12.0 and dz < C.R_SAFE
                        and (a.status == A.EMERGENCY) != (b.status == A.EMERGENCY)):
                    # A failsafe descent can't manoeuvre: the other UAV alone keeps
                    # R_SAFE, whether it is below the falling one or above it.
                    o, e, sx, sy = (b, a, -dx, -dy) if a.status == A.EMERGENCY else (a, b, dx, dy)
                    o.sep_from.append((e.pos[0], e.pos[1]))
                    ux, uy = _away(sx, sy, h, o.id)          # unit vector e -> o
                    out = 2.0 + 8.0 * max(0.0, C.R_SAFE + 12.0 - h) / 12.0
                    o.avoid = (o.avoid[0] - uy * 3.0 + ux * out, o.avoid[1] + ux * 3.0 + uy * out)
                if (C.R_SAFE and h < C.R_SAFE + 12.0 and dz < C.R_SAFE
                        and A.EMERGENCY not in (a.status, b.status)):
                    # R_SAFE assurance: inside R_SAFE + 8 m neither UAV may close in
                    # horizontally, and both side-step to their own right (they
                    # pass each other starboard to starboard, no deadlock).
                    a.sep_from.append((b.pos[0], b.pos[1]))
                    b.sep_from.append((a.pos[0], a.pos[1]))
                    if math.dist(a.pos, b.pos) < C.R_SAFE + C.AVOID_GUARD_M:
                        a.sep_close.append((b.pos[0], b.pos[1]))
                        b.sep_close.append((a.pos[0], a.pos[1]))
                    ux, uy = _away(dx, dy, h, a.id)          # unit vector b -> a
                    side = 3.0
                    out = 1.0 + 4.0 * max(0.0, C.R_SAFE + 12.0 - h) / 12.0   # and apart: the gap only grows
                    a.avoid = (a.avoid[0] - uy * side + ux * out, a.avoid[1] + ux * side + uy * out)
                    b.avoid = (b.avoid[0] + uy * side - ux * out, b.avoid[1] - ux * side - uy * out)
                d = math.dist(a.pos, b.pos)
                if C.APRON_CONTROL and self.apron_owner in (a.id, b.id):
                    # the UAV cleared for the apron never yields; the other keeps clear of it
                    ow, ot = (a, b) if a.id == self.apron_owner else (b, a)
                    if d < (C.R_SAFE or C.MIN_SEPARATION) + 8.0:
                        ux, uy = _away(ot.pos[0] - ow.pos[0], ot.pos[1] - ow.pos[1], h, ot.id)
                        ot.avoid = (ot.avoid[0] + ux * 4.0, ot.avoid[1] + uy * 4.0)
                        ot.sep_from.append((ow.pos[0], ow.pos[1]))
                        if C.R_SAFE and math.dist(ot.pos, ow.pos) < C.R_SAFE + C.AVOID_GUARD_M:
                            ot.sep_close.append((ow.pos[0], ow.pos[1]))
                    continue
                if d < C.MIN_SEPARATION:
                    ux, uy = _away(dx, dy, h, a.id)
                    push = 6.0 * (C.MIN_SEPARATION - d) / C.MIN_SEPARATION
                    a.avoid = (a.avoid[0] + ux * push, a.avoid[1] + uy * push)
                    b.avoid = (b.avoid[0] - ux * push, b.avoid[1] - uy * push)
        o = self.uav(self.apron_owner) if C.APRON_CONTROL and self.apron_owner is not None else None
        if o is not None and C.KEEP_LAND and any(
                e is not o and math.hypot(e.pos[0] - o.pos[0], e.pos[1] - o.pos[1]) < C.EMERGENCY_KEEPOUT + 10.0
                for e in falling):
            o = None                                # a failsafe descent cannot yield: the apron owner must
        if o is not None and C.APRON_FINAL_ONLY:
            px, py, _ = A.pad_position(o.id)
            if math.hypot(o.pos[0] - px, o.pos[1] - py) > 3.0:
                o = None                            # not right over its pad (final descent / climb-out): it yields
                # (no altitude condition: at its layer over the pad it must be able to START the descent,
                # else the 12 m vertical yield to UAVs holding ~60 m away stalls it: R_COMM 30 baseline 50)
        if o is not None:
            # cleared for the apron: never yields
            o.hold_vertical = o.back_off = False
            o.clear_of, o.avoid = [], (0.0, 0.0)
            # ... except at the hard floor: it does not close in on anyone just outside R_SAFE
            # (the other is being pushed clear, so this cannot deadlock)
            o.sep_from = [(v.pos[0], v.pos[1]) for v in air if v is not o
                          and math.hypot(v.pos[0] - o.pos[0], v.pos[1] - o.pos[1]) < C.R_SAFE + 3.0
                          and abs(v.pos[2] - o.pos[2]) < C.R_SAFE]

    # --------------------------------------------------------------- metrics
    def _timeline(self, now):
        if now < self._next_timeline:
            return
        self._next_timeline += 1.0
        air = [u for u in self.uavs if u.status in (A.ACTIVE, A.RTH)]
        gk = self.gcs.known
        active_ages = [now - k["last_seen"] for k in gk.values()
                       if not k["lost"] and k["status"] in (A.ACTIVE, A.RTH, A.EMERGENCY)]
        self.timeline.append({
            "t": round(now, 1),
            "delivered": len(self.gcs.delivered_ids()),
            "pois": len(self.gcs.pois),
            "airborne": len(air),
            "routed": sum(1 for u in air if self.net.connected(u.id)),
            "gcs_believed_airborne": sum(1 for k in gk.values()
                                         if k["status"] in (A.ACTIVE, A.RTH, A.EMERGENCY)),
            "gcs_lost": sum(1 for k in gk.values() if k["lost"]),
            "forwarders": len(self.net.forwarders()),
            "max_hops": max((self.net.hops.get(u.id, 0) for u in air), default=0),
            "min_battery": round(min((u.battery for u in air), default=100.0), 1),
            "hb_pdr_10s": _r(self.channel.cohort_pdr("hb", now, C.PDR_WINDOW), 1),
            "cmd_pdr_10s": _r(self.channel.cohort_pdr("cmd", now, C.PDR_WINDOW), 1),
            "gcs_active_data_age_s": _r(max(active_ages), 2) if active_ages else None,
            "queue_total": sum(len(q) for q in self.channel.queues.values()),
        })

    def _check_end(self):
        landed = self.gcs.complete_time is not None and all(
            u.status == A.FAILED or (u.status in (A.READY, A.SERVICE)
                                     and u.pos[2] <= C.PAD_Z + 0.05)
            for u in self.uavs)
        if landed and self.landed_time is None:
            self.landed_time = self.t
            self.log(f"OBSERVER: surviving fleet landed (t={self.t:.1f}s); imagery for every "
                     f"site at GCS since t={self.gcs.complete_time:.1f}s")
        if self.landed_time is not None and (self.gcs.fleet_confirmed_time is not None
                                             or self.t > self.landed_time + 15.0):
            self.done = True
            self.end_reason = "mission complete, fleet landed"
            self.log("MISSION COMPLETE: imagery at GCS "
                     f"t={self.gcs.complete_time:.1f}s · fleet landed (observer) "
                     f"t={self.landed_time:.1f}s · GCS-confirmed "
                     + (f"t={self.gcs.fleet_confirmed_time:.1f}s"
                        if self.gcs.fleet_confirmed_time is not None else "not yet"))
        elif self.t >= C.MAX_TIME:
            self.done = True
            self.end_reason = "time limit"
            self.log("time limit reached")
        if self.done:
            self.metrics.close()
            self.channel.finish(self.t)

    # --------------------------------------------------------------- results
    def results(self):
        m = self.metrics
        pois = self.gcs.pois
        delivered = [p for p in pois.values() if p["delivered"] is not None]
        sites = {}
        for pid, p in pois.items():
            sv = self.survey_done.get(pid)
            sites[pid] = {
                "priority": p["prio"],
                "added_s": _r(p["added"]),
                "surveyed_s": _r(sv[0]) if sv else None,
                "surveyed_by": sv[1] if sv else None,
                "imagery_delivered_s": _r(p["delivered"]),
                "survey_to_gcs_s": _r(p["delivered"] - sv[0]) if sv and p["delivered"] else None,
                "report_to_gcs_s": _r(p["delivered"] - p["added"]) if p["delivered"] else None,
                "within_internal_deadline": bool(sv and p["delivered"]
                                                 and p["delivered"] - sv[0] <= C.DATA_DEADLINE),
                "persons_detected": p["persons"],
                "persons_ground_truth": C.SURVIVORS_GT.get(pid),
            }
        lat = [s["survey_to_gcs_s"] for s in sites.values() if s["survey_to_gcs_s"] is not None]
        scored = [s for s in sites.values() if s["persons_detected"] is not None
                  and s["persons_ground_truth"] is not None]
        ch = self.channel

        def cls(c):
            st = ch.stats[c]
            out = {k: st[k] for k in ("generated", "delivered", "expired", "dropped",
                                      "dropped_radio_down", "lost", "lost_attempts", "hop_tx",
                                      "e2e_retransmissions", "pending_end") if st[k]}
            out["bytes_generated"] = ch.bytes[c]["generated"]
            out["bytes_on_air"] = ch.bytes[c]["hop_tx"]
            if c != "data":
                out["pdr_cohort_pct"] = _r(ch.cohort_pdr(c, self.t + 100.0), 1)
            out["latency"] = ch.latency_stats(c)
            return out
        lat_cmd = sorted(self.gcs.cmd_ack_latency)
        search_res = self._search_results() if self.search else None
        hi = [s for s in sites.values() if s["priority"] > 1]
        landings = [(u.id, t, b) for u in self.uavs for t, b in u.landings]
        faults = [f.report() for f in m.faults]
        faults += [dict(pub) for pub in self.faults
                   if pub["type"] in ("battery_sag", "swarm_blackout", "gcs_blackout", "packet_loss")]
        res = {
            "end_reason": self.end_reason,
            "sim_time_s": round(self.t, 1),
            "config": {"seed": self.seed, "radio_profile": self.net.profile,
                       "backup_policy": C.BACKUP_POLICY, "planner": type(self.gcs).__name__,
                       "link_rate_mbps": C.LINK_RATE_MBPS, "mac_retries": C.MAC_RETRIES},
            "mission": {
                "pois_total": len(self.search) if self.search else len(pois),
                "pois_delivered": len(delivered),
                "completion_pct": round(100.0 * len(delivered) / max(1, len(self.search) if self.search else len(pois)), 1),
                "completion_definition": "a site is complete when all its imagery chunks "
                                         f"({A.N_CHUNKS} x {C.CHUNK_BYTES} B) are at the GCS",
                "all_delivered_at_s": _r(self.gcs.complete_time),
                "fleet_landed_at_s_observer": _r(self.landed_time),
                "fleet_landed_confirmed_by_gcs_s": _r(self.gcs.fleet_confirmed_time),
                "unaccounted_by_gcs": sorted(u for u, k in self.gcs.known.items() if k["lost"]),
                "sites": sites,
                "survey_to_gcs_latency_s": {"mean": _r(sum(lat) / len(lat)) if lat else None,
                                            "max": _r(max(lat)) if lat else None},
                "sites_within_internal_deadline": sum(s["within_internal_deadline"]
                                                      for s in sites.values()),
                "internal_deadline_s": C.DATA_DEADLINE,
                "high_priority_response_s": [s["report_to_gcs_s"] for s in hi],
            },
            "perception": {
                "count_rule": "per site: number of static ground tracks (person boxes projected "
                              "to the ground, within 8 m of the site, seen in >= 20% of the "
                              "settled survey frames); see docs/PERCEPTION.md",
                "sites_scored": len(scored),
                "sites_exact": sum(1 for s in scored
                                   if s["persons_detected"] == s["persons_ground_truth"]),
                "persons_undercount": sum(max(0, s["persons_ground_truth"] - s["persons_detected"])
                                          for s in scored),
                "persons_overcount": sum(max(0, s["persons_detected"] - s["persons_ground_truth"])
                                         for s in scored),
                "note": "count error only: no per-person matching, so misses and false "
                        "detections at one site can cancel; empty = no detector (headless)",
            },
            "communication": {
                "connectivity_pct": round(100.0 * m.conn_sum / max(1, m.samples), 1),
                "disconnected_uav_s": round(m.disc_uav_s, 1),
                "network_state_pct": {k: round(100.0 * v / max(1e-9, m.air_s), 1)
                                      for k, v in sorted(m.state_s.items())},
                "network_state_definition": "share of time with >= 1 airborne mission UAV: "
                                            "partitioned (some UAV has no route) / connected with "
                                            "a critical relay / connected and redundant",
                "worst_critical_relay_dependants": m.max_crit,
                "outage_episodes": m.episode_summary(),
                "classes": {c: cls(c) for c in (("hb", "cmd", "ack", "data", "thumb")
                                                + (("det",) if self.search else ()))},
                "command_ack_latency_s": ({"n": len(lat_cmd),
                                           "p50": _r(lat_cmd[len(lat_cmd) // 2], 3),
                                           "p95": _r(lat_cmd[int(0.95 * (len(lat_cmd) - 1))], 3),
                                           "max": _r(lat_cmd[-1], 3)} if lat_cmd else None),
                "commands_superseded_before_delivery": self.gcs.cmd_superseded,
                "commands_discarded_stale": sum(u.cmd_stale for u in self.uavs),
                "commands_discarded_expired": sum(u.cmd_expired for u in self.uavs),
                "heartbeats_discarded_stale_at_gcs": self.gcs.hb_stale,
                "imagery_chunks_duplicate_at_gcs": self.gcs.chunk_dup,
                "airtime_s": {str(k): round(v, 1) for k, v in sorted(self.channel.airtime.items())},
                "mean_hops": round(m.hops_sum / max(1, m.hops_n), 2),
                "max_hops": m.max_hops,
            },
            "relay": {
                "energy_handovers": [self._handover_report(h, landings) for h in self.gcs.handovers],
                "redundancy_infeasible": self.gcs.redundancy_infeasible,
            },
            "faults": faults,
            "search": search_res,
            "safety": {
                "thresholds": {"near_miss_m": C.NEAR_MISS_M, "collision_proxy_m": C.COLLISION_M,
                               "note": "geometric proxies on kinematic trajectories; closest "
                                       "approach checked continuously between 64 ms samples"},
                "min_separation_m": _r(m.min_sep if m.min_sep < math.inf else None, 2),
                "near_miss_episodes": sum(1 for e in m.safety_eps if e["severity"] == "near miss"),
                "collision_proxy_episodes": sum(1 for e in m.safety_eps
                                                if e["severity"] != "near miss"),
                "controller_caused_episodes": sum(1 for e in m.safety_eps
                                                  if e["cause"] == "controller"),
                "violation_time_s": round(sum(e["duration_s"] for e in m.safety_eps), 2),
                "episodes": m.safety_eps,
                "min_terrain_clearance_cruise_m": _r(m.min_agl if m.min_agl < math.inf else None),
                "geofence_violations": m.fence_violations,
                "min_airborne_battery_pct": round(m.min_battery, 1),
                "battery_depletions": sum(1 for u in self.uavs if u.depleted),
                "landings": [{"uav": u, "t": _r(t), "battery_pct": _r(b)} for u, t, b in landings],
            },
            "information_flow": self.information_flow(),
        }
        res["constraints"] = evaluate_constraints(res)
        return res

    def _coverage(self):
        """Share of the area (10 m cells) a camera footprint ever covered, and
        how stale the picture is at the end (mean age of the last coverage).
        A coverage gap is exactly where a target could hide."""
        xmin, xmax, ymin, ymax = C.SEARCH_AREA
        total = int((xmax - xmin) // 10) * int((ymax - ymin) // 10)
        if not self.cover:
            return {"area_covered_pct": 0.0, "mean_age_s": None}
        ages = [self.t - t for t in self.cover.values()]
        return {"area_covered_pct": _r(100.0 * len(self.cover) / total, 1),
                "mean_age_s": _r(sum(ages) / len(ages), 1)}

    def _mark_send_start(self, now):
        """Organisers' 10 s rule (28 Nov): the clock starts "once you detect the POI and decide
        to send the information to base station". Observer stamp t_send: the first time after
        detection that a UAV holding the record has a radio route to the GCS (it can send)."""
        for pid, s in self.search.items():
            if s["t_detect"] is None or s.get("t_send") is not None:
                continue
            for u in self.uavs:
                if pid in u.det and u.radio_ok and u.id in self.net.hops:
                    s["t_send"] = now
                    break

    def _search_results(self):
        """Per-target search outcome (observer truth vs what the GCS received).

        spawn_to_detect: marker appears -> first onboard detection.
        detect_to_gcs:   that detection -> first report received at the GCS
                         (the 10 s requirement, Q23); both stamps are sim
                         time, i.e. one shared clock (Q29).
        """
        rows, d2g, s2d, within, errs = {}, [], [], 0, []
        s2g, within_send = [], 0
        dets = getattr(self.gcs, "detections", {})
        for pid, s in self.search.items():
            g = dets.get(pid)
            td, tg = s["t_detect"], (g["t_rx"] if g else None)
            row = {"spawn_s": s["spawn"], "detected_s": _r(td), "detected_by": s["uav"],
                   "reported_s": _r(tg),
                   "spawn_to_detect_s": _r(td - s["spawn"]) if td is not None else None,
                   "detect_to_gcs_s": _r(tg - td) if tg is not None and td is not None else None,
                   "send_to_gcs_s": (_r(tg - max(s["t_send"], td)) if tg is not None and td is not None
                                     and s.get("t_send") is not None else None),
                   "geolocation_error_m": _r(s["err"], 2) if s["err"] is not None else None}
            if row["detect_to_gcs_s"] is not None:
                d2g.append(row["detect_to_gcs_s"])
                within += row["detect_to_gcs_s"] <= C.DEADLINE["det"]
            if row["send_to_gcs_s"] is not None:
                s2g.append(row["send_to_gcs_s"])
                within_send += row["send_to_gcs_s"] <= C.DEADLINE["det"]
            if row["spawn_to_detect_s"] is not None:
                s2d.append(row["spawn_to_detect_s"])
            if s["err"] is not None:
                errs.append(s["err"])
            rows[pid] = row
        n = len(self.search)
        return {
            "targets": n, "detected": len(s2d), "reported": len(d2g),
            "reported_within_10s": within,
            "pct_reported_within_10s_of_reported": _r(100.0 * within / len(d2g), 1) if d2g else None,
            "pct_targets_reported_within_10s": _r(100.0 * within / max(1, n), 1),
            "spawn_to_detect_s": {"mean": _r(sum(s2d) / len(s2d)) if s2d else None,
                                  "max": _r(max(s2d)) if s2d else None},
            "detect_to_gcs_s": {"mean": _r(sum(d2g) / len(d2g)) if d2g else None,
                                "max": _r(max(d2g)) if d2g else None},
            "send_to_gcs_s": {"mean": _r(sum(s2g) / len(s2g)) if s2g else None,
                              "max": _r(max(s2g)) if s2g else None,
                              "definition": "first moment a UAV holding the record has a route to the GCS -> report at GCS"},
            "reported_within_10s_of_send": within_send,
            "mean_geolocation_error_m": _r(sum(errs) / len(errs), 2) if errs else None,
            "coverage": self._coverage(),
            "assumptions": {"camera_hfov_deg": C.CAMERA_HFOV_DEG, "detect_p": C.DETECT_P,
                            "detect_rate_hz": C.DETECT_RATE_HZ, "geo_err_m": C.GEO_ERR_M,
                            "max_detect_alt_m": C.MAX_DETECT_ALT},
            "targets_detail": rows,
        }

    def _handover_report(self, h, landings):
        """GCS handover record + observer-measured service to its dependants."""
        out = {k: v for k, v in h.items() if not k.startswith("_")}
        out["checks"] = {k: v for k, v in h.get("checks", {}).items() if k != "served"}
        out["landed_battery"] = next((round(b, 1) for u, t, b in landings
                                      if u == h["uav"] and t >= (h["t_start"] or 0)), None)
        t0 = h.get("t_dispatch") or h["t_start"]
        t1 = h.get("t_released")
        deps = set(h.get("dependants", []))
        rows = [r for r in self.metrics.state_log if r["uav"] in deps and r["status"] == A.ACTIVE]
        during = [r for r in rows if t0 <= r["t"] <= (t1 or self.t)]
        after = [r for r in rows if t1 is not None and t1 < r["t"] <= t1 + 30.0]
        out["observer_dependant_unrouted_s_during"] = sum(1 for r in during if not r["routed"])
        out["observer_dependant_unrouted_s_30s_after_release"] = sum(1 for r in after
                                                                     if not r["routed"])
        # Attribute every dependant outage in [dispatch, release + 30 s] to its
        # ledger cause, so a planned survey leg is not blamed on the handover.
        hi = (t1 if t1 is not None else self.t) + 30.0
        causes = {}
        for e in self.metrics.episodes:
            if e["uav"] in deps and e["start"] < hi and e["end"] > t0:
                d = min(e["end"], hi) - max(e["start"], t0)
                causes[e["cause"]] = round(causes.get(e["cause"], 0.0) + d, 1)
        planned = ("survey beyond the network", "data mule", "injected radio", "return transit")
        out["dependant_outage_by_cause_s"] = causes
        out["handover_attributable_interruption_s"] = round(sum(
            v for k, v in causes.items() if not k.startswith(planned)), 1)
        return out

    def information_flow(self):
        cmd_applied = sum(u.cmd_rx for u in self.uavs)
        return {
            "gcs_heartbeats_applied": self.gcs.hb_rx,
            "gcs_heartbeats_stale_discarded": self.gcs.hb_stale,
            "heartbeats_that_crossed_the_channel": self.via_net["hb"],
            "uav_commands_applied": cmd_applied,
            "commands_that_crossed_the_channel": self.via_net["cmd"],
            "gcs_chunks_received": self.gcs.chunk_rx,
            "chunks_that_crossed_the_channel": self.via_net["chunk"],
            "bypass": (self.gcs.hb_rx + self.gcs.hb_stale != self.via_net["hb"]
                       or cmd_applied > self.via_net["cmd"]
                       or self.gcs.chunk_rx != self.via_net["chunk"]),
        }

    # ---------------------------------------------------------- raw logs
    def write_logs(self, out_dir, tag):
        """Raw per-run logs for independent recomputation (tools/recompute_metrics.py)."""
        os.makedirs(out_dir, exist_ok=True)
        m = self.metrics

        def w(name, rows, fields):
            with open(os.path.join(out_dir, f"{name}_{tag}.csv"), "w", newline="") as f:
                wr = csv.writer(f)
                wr.writerow(fields)
                wr.writerows(rows)
        w("packets", [[uid] + r[:7] + ["" if r[7] is None else "|".join(map(str, r[7]))]
                      for uid, r in self.channel.records.items()],
          ["uid", "class", "src", "dst", "t_gen", "t_delivered", "outcome", "hops", "chunk_key"])
        w("routes", m.route_log, ["t", "uav", "routed", "hops", "parent", "status"])
        for name, rows in (("state", m.state_log), ("timeline", self.timeline)):
            if rows:
                with open(os.path.join(out_dir, f"{name}_{tag}.csv"), "w", newline="") as f:
                    wr = csv.DictWriter(f, fieldnames=list(rows[0]))
                    wr.writeheader()
                    wr.writerows(rows)
        with open(os.path.join(out_dir, f"ledger_{tag}.json"), "w") as f:
            json.dump({"per_uav_route_episodes": m.episodes,
                       "mission_partition_episodes": m.mission_eps,
                       "gcs_silence_episodes": m.silences,
                       "safety_episodes": m.safety_eps}, f, indent=1, default=list)
        with open(os.path.join(out_dir, f"gcs_events_{tag}.csv"), "w", newline="") as f:
            wr = csv.writer(f)
            wr.writerow(["t", "uav", "event"])
            for t, uid in self.gcs.lost_events:
                wr.writerow([round(t, 3), uid, "declared_lost"])
            for t, uid in self.gcs.emergency_events:
                wr.writerow([round(t, 3), uid, "emergency_reported"])
        with open(os.path.join(out_dir, f"events_{tag}.log"), "w") as f:
            for t, msg in self.events:
                src = "GCS" if msg.startswith("GCS:") else "OBSERVER"
                f.write(f"[t={t:7.2f}s] [{src}] {msg}\n")


def evaluate_constraints(res):
    """Predeclared internal constraints (config.CONSTRAINTS) -> pass/fail."""
    K = C.CONSTRAINTS
    m, s = res["mission"], res["safety"]
    n = max(1, m["pois_total"])
    hp = m["high_priority_response_s"]
    checks = {
        "eventually_complete": m["pois_delivered"] == m["pois_total"],
        "imagery_complete_by": (m["all_delivered_at_s"] is not None
                                and m["all_delivered_at_s"] <= K["imagery_complete_by_s"]),
        "fleet_landed_by": (m["fleet_landed_at_s_observer"] is not None
                            and m["fleet_landed_at_s_observer"] <= K["fleet_landed_by_s"]),
        "high_priority_response": all(v is not None and v <= K["high_priority_response_s"]
                                      for v in hp),
        "timely_sites": m["sites_within_internal_deadline"] / n >= K["timely_sites_min_frac"],
        "separation": not any(e["cause"] == "controller" and e["min_m"] < K["min_separation_m"]
                              for e in s["episodes"]),
        "no_collision": s["collision_proxy_episodes"] <= K["collisions"],
        "geofence": s["geofence_violations"] <= K["geofence_violations"],
        "no_depletion": s["battery_depletions"] <= K["battery_depletions"],
        "landing_reserve": all(x["battery_pct"] >= K["min_landing_battery_pct"] - 1e-6
                               for x in s["landings"]),
    }
    if res.get("search"):
        # Search mode: there is no site imagery or timeliness-of-imagery notion;
        # judge reports within the 10 s limit instead.
        for k in ("imagery_complete_by", "timely_sites", "high_priority_response"):
            checks.pop(k, None)
        sr = res["search"]
        checks["reports_within_10s"] = (sr["reported"] > 0 and
                                        sr["reported_within_10s"] / sr["reported"]
                                        >= K.get("reports_within_10s_min_frac", 0.9))
    checks["operational_success"] = all(checks.values())
    return checks


def _away(dx, dy, h, uid):
    """Unit vector along (dx, dy); a fixed per-UAV direction if they are
    exactly stacked (so the push is never zero)."""
    if h > 1e-3:
        return dx / h, dy / h
    a = uid * 2.399963                      # golden angle: distinct per UAV
    return math.cos(a), math.sin(a)


def _r(v, nd=1):
    return None if v is None else round(v, nd)
