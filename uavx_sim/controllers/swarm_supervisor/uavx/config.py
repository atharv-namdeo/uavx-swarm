"""Scenario and model parameters for the UAV-X Stage 1 PoC (v3, BVLOS scale).

All distances are metres, times are seconds, battery is percent.
Coordinates are ENU (x east, y north, z up), matching Webots' default.

Scale rationale:
  * Visual line of sight for a small multirotor ends around 400-500 m, so a
    2 km x 2 km operating area with sites up to ~2.4 km from the GCS is
    genuinely beyond visual line of sight.
  * 600 m air-to-air range is a conservative figure for a low-power 2.4 GHz
    mesh radio with omni antennas (longer-range links exist but cost weight
    and power). It keeps multi-hop relaying necessary at this scale.
  * 15 m/s cruise, 5 m/s climb, ~30 min endurance and 60-92 m altitude
    layers (below the 120 m ceiling) are typical of a Mavic-class airframe.
"""
import os as _os

# --- Simulation ------------------------------------------------------------
DT = 0.064                  # step, matches Webots basicTimeStep = 64 ms
MAX_TIME = 2400.0           # hard stop for a run
SEED = 7                    # packet-loss RNG seed (runs are reproducible)

# --- Operating area --------------------------------------------------------
GEOFENCE = (-1000.0, 1000.0, -1000.0, 1000.0)   # xmin, xmax, ymin, ymax
FENCE_MARGIN = 30.0         # targets are kept this far inside the fence
SEARCH_AREA = GEOFENCE      # the area to be searched; the fence may be larger (apron outside the area)
ALT_CEILING = 120.0         # regulatory ceiling

GCS_POS = (-850.0, -850.0, 8.0)   # ground control station antenna

# --- Fleet -----------------------------------------------------------------
NUM_UAVS = 5
CRUISE_SPEED = 15.0         # horizontal m/s
CLIMB_SPEED = 5.0           # vertical m/s
BASE_ALT = 60.0             # UAV i cruises at BASE_ALT + (i-1)*ALT_STEP
ALT_STEP = 8.0              # -> altitude layering gives vertical separation
PAD_SPACING = 6.0           # each UAV has its own landing pad next to the GCS
PAD_Z = 0.3
MIN_SEPARATION = 5.0        # repulsive fallback kicks in below this 3D range
EMERGENCY_DESCENT = 2.5     # m/s controlled descent after a critical fault
EMERGENCY_KEEPOUT = 15.0    # m horizontal clearance others keep from a failsafe descent column

# Starting charge per UAV (a real fleet is never uniformly full).
INITIAL_BATTERY = [100.0, 100.0, 48.0, 100.0, 85.0]

# --- Battery model ---------------------------------------------------------
DRAIN_CRUISE = 0.055        # %/s while translating  (~30 min endurance)
DRAIN_HOVER = 0.050         # %/s while hovering
RESERVE = 15.0              # % that must remain on landing
# Pad service is a battery SWAP, not charging: after landing the UAV is in
# SERVICE for SWAP_TIME seconds (pack exchange + checks), then has a full
# pack. 60 s is time-compressed (a real field swap is ~2-5 min); disclosed.
SWAP_TIME = 60.0
# Legacy names kept for readers of older results.
RECHARGE_RATE = None
READY_LEVEL = 95.0          # a UAV that starts below this is sent for a swap first

# --- Communication model ---------------------------------------------------
# Radio profile: "simple" (baseline, distance-threshold), "degraded" (shorter
# range, steeper edge loss) or "shadowed" (simple + terrain line of sight).
# The two stress profiles are uncalibrated sensitivity cases.
RADIO_PROFILE = "simple"
DEGRADED_RANGE = 480.0
DEGRADED_LOSS_EDGE = 0.35
SHADOW_CLEARANCE = 25.0     # m of terrain clearance below which extra loss applies
SHADOW_LOSS = 0.30
COMM_RANGE = 600.0          # hard link cutoff
RELAY_SPACING = 0.8 * COMM_RANGE  # planner spaces relays this far apart
LOSS_BASE = 0.01            # per-hop packet loss at zero distance
LOSS_EDGE = 0.20            # extra loss approaching COMM_RANGE, ~(d/R)^4
HEARTBEAT_PERIOD = 0.5      # UAV -> GCS telemetry
COMMAND_PERIOD = 0.5        # GCS -> UAV tasking
LOST_TIMEOUT = 3.0          # GCS declares a UAV lost after this silence
REQUEUE_AFTER_LOST = 240.0  # upper bound: re-plan a silent surveyor's PoI after this long
SILENT_SURVEY_SLACK = 60.0  # s added to a silent surveyor's expected out-and-back time
HP_UNEXPLAINED_SILENCE_REQUEUE = False   # optional variant, benchmarked separately (off in the demo)
LOST_LINK_WITH_DATA = 3.0   # UAV holding data flies back to the network after this
LOST_LINK_RELAY = 3.0       # an orphaned relay (and its fragment) falls back toward the GCS after this
LOST_LINK_ABORT = 120.0     # any UAV returns toward the GCS after this silence
MULE_HYSTERESIS = True      # False = the recorded v3 behaviour (range-edge dithering), for A/B only

# Shared channel (comms.Channel): every hop of every packet costs airtime at
# the sender and silences its radio neighbours; see comms.py.
LINK_RATE_MBPS = 4.0        # PHY rate of the shared channel
MAC_OVERHEAD = 0.0005       # s per transmission (preamble, MAC ack, backoff)
MAC_RETRIES = 3             # per-hop retries after a failed attempt (802.11-style)
HOP_LATENCY = 0.02          # s per hop of processing/forwarding
QUEUE_LIMIT = 64            # packets per node, tail drop
HB_BYTES = 200              # heartbeat: pos, battery, status, task, route, data held, cmd ack
CMD_BYTES = 300             # command: task + delivery acks + seq + expiry
ACK_BYTES = 40              # end-to-end imagery chunk acknowledgement (GCS -> UAV)
THUMB_BYTES = 8000          # live-feed thumbnail (160x120 JPEG)
THUMB_PERIOD = 2.0          # s per thumbnail per airborne UAV
SURVEY_DATA_MB = 1.5        # imagery bundle per site (~8 geotagged JPEGs)
CHUNK_BYTES = 32768         # imagery chunk
DATA_WINDOW = 4             # imagery chunks in flight per UAV (sliding window)
CHUNK_RTO = 4.0             # s without an end-to-end ack -> retransmit the chunk
# Per-class deadline: a packet not delivered within this is expired (control
# traffic) and counts as not delivered in the cohort PDR.
DEADLINE = {"hb": 2.0, "cmd": 2.0, "ack": 5.0, "thumb": 2.0, "data": 1e9, "det": 10.0}
COMMAND_EXPIRY = 2.0        # a UAV ignores a command older than this

# Metric definitions (ours, not organiser rules; see docs/METRICS.md).
PDR_WINDOW = 10.0           # s, "recent" PDR cohort window
STABLE_WINDOW = 5.0         # s, required population must stay routed this long
FAULT_WINDOW = 180.0        # s, attribution window of a fault's recovery metrics
EPISODE_MERGE_GAP = 1.0     # s, route gaps closer than this are one outage episode
DATA_DEADLINE = 60.0        # s, INTERNAL benchmark: survey-complete -> imagery at GCS

# --- Declared operational constraints (INTERNAL, predeclared 2026-09-25) -----
# UAV-X has published no timing thresholds for Stage 1, so these are our own
# test constraints, fixed before re-running any comparison. A run can be
# "eventually complete" and still fail them.
CONSTRAINTS = {
    "imagery_complete_by_s": 900.0,      # all site imagery at the GCS
    "fleet_landed_by_s": 1200.0,         # every surviving UAV on its pad
    "high_priority_response_s": 240.0,   # new high-priority report -> its imagery at GCS
    "timely_sites_min_frac": 0.75,       # sites within DATA_DEADLINE
    "min_separation_m": 5.0,             # no controller-caused separation below this
    "collisions": 0,                     # no geometric contact (< 1.5 m, proxy)
    "geofence_violations": 0,
    "battery_depletions": 0,
    "min_landing_battery_pct": 15.0,     # the reserve
}

# --- Energy-aware relay management ------------------------------------------
# The GCS only assigns a slot if, from what it knows,
#     E_remaining > E_transit + E_on_station + E_return + E_reserve
# and it starts a relay handover once a relay's margin above (return + reserve)
# drops below HANDOVER_MARGIN. The onboard RTH (margin < 5%) is the backstop.
ON_STATION_BUDGET = 120.0   # s of hover budgeted when assigning a slot
HANDOVER_MARGIN = 12.0      # % margin at which the GCS dispatches a replacement
HANDOVER_RANGE = 60.0       # replacement this close to the slot and linked -> on station
HANDOVER_HOLD = 5.0         # s all dependants must stay served through the replacement
HANDOVER_TIMEOUT = 120.0    # s from dispatch before the handover is declared degraded
HANDOVER_CRITICAL = 7.0     # % margin below which the outgoing relay leaves regardless
BACKUP_OFFSET = 110.0       # m, lateral offset of a backup relay from the relay it shadows
# "spare": a backup relay only when a UAV is left over after every site is
# covered. "reserve": always hold one UAV back as a backup beside any relay
# carrying >= BACKUP_MIN_DEPENDANTS others (slower coverage, no single point
# of failure there). tools/evaluate.py measures both.
BACKUP_POLICY = "spare"      # "spare" | "reserve" | "conditional" (see gcs.py)
BACKUP_MIN_DEPENDANTS = 2
CONDITIONAL_DEPENDANTS = 3

# --- Mission ---------------------------------------------------------------
SURVEY_RADIUS = 5.0
SURVEY_TIME = 10.0
SURVEY_STANDOFF = 0.8       # hover this many cruise-altitudes back from a PoI
PLAN_PERIOD = 1.0

# Ground truth: survivors placed at each site in the world (tools/make_world.py
# uses this table). Only used to score perception, never by the swarm.
SURVIVORS_GT = {"P1": 3, "P2": 2, "P3": 4, "P4": 3, "P5": 2, "P6": 3, "P7": 4, "H1": 3}

# (id, x, y, priority). Priority 1 = normal, 2 = high.
POIS = [
    ("P1", -400.0, -600.0, 1),
    ("P2", -700.0, -100.0, 1),
    ("P3", 100.0, -700.0, 1),
    ("P4", 300.0, 200.0, 1),
    ("P5", -200.0, 700.0, 1),
    ("P6", 750.0, -200.0, 1),
    ("P7", 550.0, 550.0, 1),
]

# Scripted disturbances, used for the demo video and the headless benchmark.
# "fail" and "radio" pick their victim at runtime (the busiest relay / the
# deepest node) so the fault always lands where it hurts most.
#   fail "hard":     motor fault AND radio lost -> no EMERGENCY heartbeat; the
#                    GCS only finds out by timeout (the hard case).
#   fail "failsafe": motor fault, radio survives the controlled descent.
#   battery_sag:     an ENERGY-AVAILABILITY fault on the GCS-side relay: this
#                    much usable charge disappears at once (an abstraction of
#                    a failed cell; no voltage/current model).
# The critical fault is an ABSTRACTED mobility/fault response: the UAV makes
# a controlled vertical descent; no rotor-out dynamics are modelled.
SCENARIO = [
    (150.0, "fail", "hard"),
    (220.0, "new_poi", ("H1", -600.0, 850.0, 2)),
    (300.0, "radio", 45.0),
    (360.0, "battery_sag", 52.0),
]

# Safety thresholds (INTERNAL test meaning, geometric proxies: flight is
# kinematic, so there is no physical collision detection).
NEAR_MISS_M = 5.0           # separation target; closer = near-miss episode
COLLISION_M = 1.5           # geometric contact proxy (rotor-disc scale)

# --- Search for hidden, time-spawning targets (Stage 2) ----------------------
# Stage 1 knew every site from the start. In Stage 2 the targets (ArUco-marked
# POIs) spawn at preset times and must be FOUND by camera. A non-empty
# HIDDEN_TARGETS switches the GCS to the search planner (gcs.SearchStation).
CAMERA_ASPECT = 0.75        # image height / width (640 x 480)
DETECT_CURVE = None         # [(altitude m, detection probability)]; None = DETECT_P up to MAX_DETECT_ALT
RANDOM_TARGETS = None       # None, or (count, n_at_start, t_first, t_last): a new random layout per seed
HIDDEN_TARGETS = []         # (id, x, y, priority, spawn_time_s); empty = Stage 1 behaviour
SEARCH = False              # turned on by the stage 2 profile below
SEARCH_DURATION = 900.0     # s of searching before the GCS recalls the fleet
CAMERA_HFOV_DEG = float(__import__("os").environ.get("UAVX_HFOV", "90"))      # nadir camera horizontal field of view; the team's choice (Q17)
MAX_DETECT_ALT = 60.0       # m; ASSUMPTION: marker not resolvable above this height. E.g. a 0.5 m
                            # marker, 1920 px sensor, 90 deg lens and >= 8 px needed gives 60 m.
                            # The organisers' marker size is not known: ask.
DETECT_RATE_HZ = float(_os.environ.get("UAVX_DETECT_HZ", "2.0"))  # detector runs this often (planned Jetson 2 Hz;
                            # measured 28 fps under full load on the Jetson, camera-bound at ~10 Hz)
DETECT_P = 0.85             # per-run detection probability, marker in view (assumption)
GEO_ERR_M = float(_os.environ.get("UAVX_GEOERR", "3.0"))  # 1-sigma geolocation error per axis (assumption;
                            # measured 0.1-0.3 m hovering, ~1 m moving: docs/PERCEPTION.md)
SWATH_OVERLAP = 0.9         # lane spacing = footprint width x this
DET_BYTES = 12000           # detection report: position, time, 160x120 JPEG thumbnail
DET_RETRY_S = 1.5           # an unacknowledged detection is re-sent this often
LANE_HOLD_S = 120.0         # a silent searcher keeps its lane this long before the GCS gives it away
SEARCH_MODE = "lanes"       # "lanes" (independent lawnmower lanes) | "arm" (connected wiper chain)
ARM_SPACING = 80.0          # m between neighbouring ranks of the wiper chain (< COMM_RANGE)
ARM_R0 = 70.0               # m, radius of rank 0 from the GCS
ARM_SINGLE_PASS = True      # one radial pass per sweep (see agent.arm_passes)
ARM_SPACING_MIN = 60.0      # m, tightest chain spacing considered
ARM_SPACING_MAX = 90.0      # m, widest spacing that keeps a safe margin inside COMM_RANGE
ARM_LAUNCH_GAP = 8.0        # s between launches, outermost rank first (no overtaking on the way out)
ARM_REJOIN_S = 5.0          # s without the GCS before a chain UAV starts closing up
ARM_REJOIN_STEP = 6.0       # s per rank of closing up while it stays out of contact
ARM_MIN_SPACING = 20.0      # m, outer ranks never close up tighter than this (safety)
ARM_HOLD_S = 30.0           # s a just-lost UAV keeps its rank in the chain
ARM_SPEED_FRAC = 0.9        # outermost rank flies at this fraction of cruise speed
SEARCH_RELAYS = 0           # UAVs flown as a relay chain toward the searchers (stage 2 profile sets it)

# --- Organiser-world safety and fleet management (off unless the organiser profile sets them) ---
PADS = None                 # None = pads next to GCS_POS (Stage 1); (x, y0, spacing) = the organisers' pad row
FENCE_RECTS = None          # None = GEOFENCE is the fence; else the fence is this union of (xmin, xmax, ymin, ymax)
APRON_FINAL_ONLY = False    # the UAV cleared for the apron keeps right of way only over its own pad, below its layer
APRON_FIX = False           # new fence: an apron owner stalled next to a pinned UAV loses the clearance for a while
APRON_HOLD_OUT = False      # new fence: a UAV that just took off keeps the apron until R_SAFE + 45 m from its pad
APRON_STALL_S = 15.0        # APRON_FIX: an owner at its layer that gets no closer to its pad for this long ...
APRON_BAR_S = 30.0          # ... next to another UAV loses the clearance for this long
PADS_PER_ROW = 6            # organisers' apron: 6 pads per row, next row `spacing` m further west
PAD_LIST = None             # explicit [(x, y)] per UAV id (the Gazebo client reads them from the manifest)
R_SAFE = None               # organisers' minimum inter-UAV distance (params.yaml); None = Stage 1 layering only
APRON_CONTROL = False       # GCS clears one UAV at a time to take off / land; the rest hold clear of the apron
APRON_REQUEST_R = 150.0     # m from its pad at which a returning UAV asks for the apron
RTH_MARGIN = 5.0            # % above (energy home + reserve) at which a UAV turns for home
PRESUME_DEAD = "timer"      # "timer": a silent searcher is dead after LANE_HOLD_S; "battery": only once
                            # it would have had to land (it is always heard on its pad), see gcs.SearchStation
PRESUME_DEAD_SLACK = 90.0   # s added to the battery bound
MULE_ALT = None             # height above ground over a mule slot (None = stay at cruise height)
MULE_SLOTS = None           # None = carry data back to the GCS itself; else [(x, y)] contact points off the apron
PRIORITY_TASKS = False      # search mode: new high-priority regions are surveyed by the first reachable UAV
STABLE_LANES = False        # search mode: fixed strips, a lost UAV's span merges into a neighbour's
SEARCH_SPARES = 0           # STABLE_LANES: UAVs kept on the pad (always in GCS range) as standby: they
                            # take over a lost UAV's strips, relieve a searcher coming home for a battery
                            # swap, and answer new priority tasks at once
SHADOW_AFTER_S = None       # STABLE_LANES + standby: a searcher silent this long gets the idle standby
                            # sweeping its strips too (takes over at once if it turns out lost)
SHADOW_MAX_S = None         # bounded shadow: the standby sweeps a silent strip at most this long (from
                            # take-off), then comes back to the pad; it ends early if it meets the owner
SHADOW_PROOF_S = 240.0      # bounded shadow: s spent sweeping the owner's strip WITHOUT meeting it that
                            # count as evidence the owner is lost (revisable: heard again -> alive)
GOSSIP = False              # UAVs in radio reach of each other swap undelivered detection records, so a
                            # find reaches the GCS through any carrier even if its finder fails
GOSSIP_PERIOD = 1.0         # s between record exchanges on a live air-to-air link
EARLY_SWAP_S = None         # search mode: in this window before the last site appears, a searcher whose
                            # battery will not last to the end of the search swaps early (None = off)
RELIEF_AHEAD = False        # search mode + standby: launch the standby to a searcher's strips before that
                            # searcher must turn home (predicted from its last heard battery), not after it lands
RELIEF_ROTATE = False       # RELIEF_AHEAD: also relieve the lowest-battery searcher (below ROT_BAT %)
ROT_BAT = 80.0              # whenever the standby is free, so swaps spread over the mission
PASS_CIRCULATION = False    # stable lanes, even pass count: passes flown in a fixed direction (see agent._stalest_pass)
RELIEF_SEEK_S = 400.0       # a relieving UAV circulates against the owner at most this long
RELIEVED_RETASKABLE = False # a relieved searcher flies home on a HOME task (re-taskable, e.g. for a
                            # priority region) instead of in RTH, which ignores every new task
HOME_LISTEN_S = 10.0        # RELIEVED_RETASKABLE: s a relieved UAV listens at the mule slot before landing
PRIORITY_DEADLINE = None    # s of slack: a priority region not delivered by (expected round trip + this)
                            # goes to a second UAV as well (its first responder may have failed silently)
MULE_LINGER_S = None        # s a mule stays at its slot after its imagery is acked (to pick up a new task)
MULE_DEFER_S = None         # searcher out of GCS range with a new detection keeps sweeping its strip until the
                            # oldest undelivered detection is this old, then carries the batch back (None = at once)
SPAN_PUSH = False           # STABLE_LANES: update an out-of-contact searcher's task when its span changes
PASS_RESUME = False         # STABLE_LANES: after an interruption, resume a part-swept pass where it was left
SHADOW_MET_ALIVE = False    # shadow selection counts silence from when a shadow last met the owner
SPAN_GOSSIP = False         # GCS strip book in every command, passed UAV to UAV: an out-of-range searcher learns a merged span
PASS_CREDIT = False         # STABLE_LANES: a pass left part-way counts as part-swept when picking the stalest pass
DEAF_GUARD = False          # time the GCS's own radio is down does not count toward presuming a UAV lost
AVOID_GUARD = 0             # 1: the summed avoidance push never closes in on a UAV inside R_SAFE + 12 m (horizontal);
                            # 2: only on a UAV already closer than R_SAFE + AVOID_GUARD_M in 3-D (a safety net)
AVOID_GUARD_M = 1.5
KEEP_LAND = False           # near a failsafe descent above: finish landing / hold, never climb toward it
VSEP_GUARD = False          # vertical safety net: no climb/descent toward a UAV inside R_SAFE + AVOID_GUARD_M
IF_LOST_LATE_S = 60.0       # s past its latest live landing time before a silent searcher counts as overdue
IF_LOST = False             # no standby left: commands carry "if UAVx is not heard by t, take its strips too"
EMERGENCY_SEP = False       # R_SAFE hold also around a failsafe descent (from above as well as below)
MULE_DEFER_MIN_D = 0.0      # ... only when the trip back is longer than this (m): near strips deliver at once
ROT_KEEP = 0                # rotation never takes the last ROT_KEEP standbys (kept for priority / failures)
ROT_GAP_S = 0.0             # s between rotation reliefs
RELIEF_LEAD_S = 30.0        # RELIEF_AHEAD: s of slack on top of the standby's flight time to the strips
CHECKIN_S = None            # search mode: a searcher silent this long flies back into GCS range once
                            # (proof of life, collects new tasks); None = never


def _fence_slots(r_comm, r_safe, gcs, pads, n_uavs, rects, per_row=6):
    """Two mule contact slots inside the geofence (FENCE_RECTS): as far toward the forest as the radio
    allows (3-D distance to the GCS antenna <= 0.7 R_COMM, the clean band), R_SAFE + 2 m from every pad
    in use and R_SAFE + 2 m apart (mirrored in y), >= 3 m inside the fence. If no slot qualifies (very
    short radio), the pair with the most pad clearance within reach. -> ([(x, y), (x, -y)], alt)"""
    gx, gy, gz = gcs
    px, py0, step = pads
    used = [(px - (k // per_row) * step, py0 + (k % per_row) * step) for k in range(n_uavs)]
    inside = lambda x, y: any(a + 3.0 <= x <= b - 3.0 and c + 3.0 <= y <= d - 3.0 for a, b, c, d in rects)
    half = max(11.0, (r_safe + 2.0) / 2.0)
    best = None
    for reach_f in (0.7, 0.8, 0.9):
        reach = reach_f * r_comm
        for alt in (15.0, 12.0, 10.0):
            for yi in range(int(half), 61):
                y = float(yi)
                for xi in range(-628, -519):
                    x = float(xi)
                    if not (inside(x, y) and inside(x, -y)):
                        continue
                    if ((x - gx) ** 2 + max(abs(y - gy), abs(-y - gy)) ** 2 + (alt - gz) ** 2) ** 0.5 > reach:
                        continue
                    clear = min(min(((x - a) ** 2 + (y - b) ** 2) ** 0.5, ((x - a) ** 2 + (y + b) ** 2) ** 0.5)
                                for a, b in used)
                    ok = clear >= r_safe + 2.0
                    key = (ok, round(x / 5.0) if ok else round(clear), alt, -abs(y))   # 5 m bins, then higher
                    if best is None or key > best[0] or (key == best[0] and x > best[1]):
                        best = (key, x, y, alt)
        if best is not None and best[0][0]:
            break
    if best is None:                                  # nothing in reach at all: the old slots' position
        return [(gx - 10.0, half), (gx - 10.0, -half)], 12.0
    _, x, y, alt = best
    return [(x, y), (x, -y)], alt


def load_params(path=None):
    """The organisers' evaluation parameters (test/params.yaml: R_SAFE, R_COMM,
    T_MAX_BATTERY). They say they will change these for the judged runs, so they
    are read at run time. Path: $UAVX_PARAMS, else params.yaml next to uavx_sim/.
    Plain `KEY: number` lines; no YAML library needed."""
    import os
    import re
    path = path or os.environ.get("UAVX_PARAMS") or os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "params.yaml")
    out = {"R_SAFE": 20.0, "R_COMM": 50.0, "T_MAX_BATTERY": 20.0}     # organiser defaults (test/params.yaml)
    try:
        with open(path) as f:
            for line in f:
                m = re.match(r"\s*([A-Z_]+)\s*:\s*([-+0-9.eE]+)", line)
                if m and m.group(1) in out:
                    out[m.group(1)] = float(m.group(2))
    except OSError:
        pass
    return out


# =============================================================================
# Stage 2 profile (PUSHPAK GC-1, 29 Oct technical Q&A with Prof. Sujit)
#
# Activated with the environment variable UAVX_PROFILE=stage2. The default
# (Stage 1) values above are untouched, so the Stage 1 tests and results
# still reproduce.
#
# Fixed by the organisers (Q&A): 500 m x 500 m area (Q6), 20 min maximum
# endurance (Q7), 100 m maximum communication range (Q13), 10 m/s recommended
# speed (Q12), no minimum landing reserve (Q9), 10 s detection-to-GCS limit
# (Q23, not yet enforced here), GPS and a camera are mandatory (Q14).
# Our choices (team-defined, Q10/Q18): fleet size, altitude layers, GCS spot.
# =============================================================================
import os as _os

if _os.environ.get("UAVX_PROFILE", "").lower() == "stage2":
    PROFILE = "stage2"
    MAX_TIME = 1500.0

    GEOFENCE = (-250.0, 250.0, -250.0, 250.0)
    SEARCH_AREA = GEOFENCE
    FENCE_MARGIN = 15.0
    # ASSUMPTION: the organisers' GCS position is not stated; midpoint of the
    # south edge, so no site is further than ~480 m. Update once confirmed.
    GCS_POS = (0.0, 0.0, 8.0) if _os.environ.get("UAVX_GCS", "south") == "centre" else (0.0, -235.0, 8.0)

    CRUISE_SPEED = 10.0
    CLIMB_SPEED = 3.0
    BASE_ALT = 30.0
    ALT_STEP = 6.0                     # PAD_SPACING stays 6 m: pads must be >= MIN_SEPARATION apart

    DRAIN_CRUISE = 100.0 / 1200.0      # %/s -> 20 min of translation
    DRAIN_HOVER = 0.0758               # same hover/cruise ratio as Stage 1
    RESERVE = 10.0                     # our margin; the organisers prescribe none (Q9)

    COMM_RANGE = 100.0
    RELAY_SPACING = 0.8 * COMM_RANGE
    DEGRADED_RANGE = 80.0
    BACKUP_OFFSET = 30.0
    HANDOVER_RANGE = 20.0

    REQUEUE_AFTER_LOST = 120.0
    SILENT_SURVEY_SLACK = 30.0
    DATA_DEADLINE = 30.0

    POIS = [
        ("P1", -150.0, -180.0, 1),
        ("P2", -200.0, -40.0, 1),
        ("P3", 30.0, -200.0, 1),
        ("P4", 100.0, 60.0, 1),
        ("P5", -60.0, 190.0, 1),
        ("P6", 190.0, -60.0, 1),
        ("P7", 150.0, 170.0, 1),
    ]
    SCENARIO = [
        (60.0, "fail", "hard"),
        (90.0, "new_poi", ("H1", -150.0, 200.0, 2)),
        (120.0, "radio", 20.0),
        (150.0, "battery_sag", 52.0),
    ]
    CONSTRAINTS = dict(CONSTRAINTS,
                       imagery_complete_by_s=500.0,
                       fleet_landed_by_s=1150.0,       # search runs to SEARCH_DURATION, then recall
                       reports_within_10s_min_frac=0.9,
                       high_priority_response_s=120.0)

    # --- search (see the block near the top) -------------------------------
    # Hidden targets: (id, x, y, priority, spawn time s). Some exist from the
    # start, the rest appear mid-mission (Q19/Q20). Positions are our own test
    # layout, NOT the organisers' scenario.
    HIDDEN_TARGETS = [
        ("T1", -150.0, -180.0, 1, 0.0),
        ("T2", -200.0, -40.0, 1, 0.0),
        ("T3", 30.0, -200.0, 1, 0.0),
        ("T4", 100.0, 60.0, 1, 0.0),
        ("T5", -60.0, 190.0, 1, 150.0),
        ("T6", 190.0, -60.0, 1, 300.0),
        ("T7", 150.0, 170.0, 1, 450.0),
        ("T8", -150.0, 200.0, 2, 600.0),
    ]
    SEARCH = True
    NUM_UAVS = int(_os.environ.get("UAVX_N", "6"))         # fleet size is the team's choice (Q10)
    INITIAL_BATTERY = [100.0] * NUM_UAVS                   # assumption: the fleet starts fully charged
    BASE_ALT = float(_os.environ.get("UAVX_BASEALT", "35"))                                        # layers stay between 40 m and MAX_DETECT_ALT,
    ALT_STEP = min(5.0, (MAX_DETECT_ALT - BASE_ALT) / max(1, NUM_UAVS - 1))   # as far apart as that allows
    ARM_SPACING = float(_os.environ.get("UAVX_SPACING", "63"))
    SEARCH_DURATION = float(_os.environ.get("UAVX_DURATION", "900"))
    MAX_TIME = 1500.0
    CONSTRAINTS = dict(CONSTRAINTS, min_landing_battery_pct=RESERVE)   # our own reserve (none prescribed, Q9)
    LOST_LINK_ABORT = 300.0   # a searcher legitimately spends long stretches out of contact
    SCENARIO = [               # disturbances during the search (no scripted new_poi: targets spawn instead)
        (200.0, "fail", "hard"),
        (400.0, "radio", 20.0),
        (550.0, "battery_sag", 40.0),
    ]
    # Number of UAVs that fly as a relay chain from the GCS toward the searchers
    # (the rest search). Override for experiments: UAVX_RELAYS=2.
    SEARCH_RELAYS = int(_os.environ.get("UAVX_RELAYS", "0"))
    # Stage 2 search strategy; override with UAVX_SEARCH=lanes|arm
    SEARCH_MODE = _os.environ.get("UAVX_SEARCH", "auto")

    # --- the organisers' world (uavsim manual + organiser_default.yaml) -------------
    # UAVX_WORLD=organiser. Every number below is from their documents, except
    # where marked ASSUMED. UAVX_RCOMM sets the radio range: the organiser default
    # is 50 m, the technical Q&A allowed up to 100 m (test it as an explicit override).
    if _os.environ.get("UAVX_WORLD", "") == "organiser":
        # Organisers' world at commit 1c84ba1 (24 Nov 2026): 1 km x 1 km forest, GCS
        # at x = -615, pads at x = -606, y = -15 + 6 i (measured, docs/ORGANISER_ENV.md).
        PROFILE = "stage2-organiser"
        PARAMS = load_params()
        # Fleet (team's choice, Q10; 24 pads): 7 searchers + 1 standby on the pad won the
        # category benchmark (tools/org_categories.py, docs/ORGANISER_CATEGORIES.md).
        NUM_UAVS = int(_os.environ.get("UAVX_N", "8"))
        INITIAL_BATTERY = [100.0] * NUM_UAVS
        SEARCH_AREA = (-500.0, 500.0, -500.0, 500.0)       # forest, 1000 x 1000 m (manual section 1)
        GEOFENCE = (-640.0, 500.0, -500.0, 500.0)          # forest plus the open ground and apron to the west
        if _os.environ.get("UAVX_FENCE2", "1") == "1":
            # Organisers, 30 Nov: the geofence is the forest, the 100 m corridor in front of the GCS
            # (x -600..-500, full width) and the GCS apron (30 x 42 m: x -630..-600, y -21..21).
            # West of x = -600 only the apron is inside. GEOFENCE stays the bounding box.
            FENCE_RECTS = [(-600.0, 500.0, -500.0, 500.0), (-630.0, -600.0, -21.0, 21.0)]
            GEOFENCE = (-630.0, 500.0, -500.0, 500.0)
            APRON_FIX = _os.environ.get("UAVX_APRONFIX", "1") in ("1", "2")
            APRON_HOLD_OUT = _os.environ.get("UAVX_APRONFIX", "1") == "2"
        GCS_POS = (-615.0, 0.0, 2.0)                       # manifest gcs.pose_enu
        PADS = (-606.0, -15.0, 6.0)                        # pad row: x, first y, spacing (manifest spawn poses)
        FENCE_MARGIN = 15.0
        COMM_RANGE = float(_os.environ.get("UAVX_RCOMM", PARAMS["R_COMM"]))
        RELAY_SPACING = 0.8 * COMM_RANGE
        DEGRADED_RANGE = 0.8 * COMM_RANGE
        CAMERA_HFOV_DEG = 115.0                            # 640 x 480, 2.0 rad (manual section 5.2)
        CAMERA_ASPECT = 480.0 / 640.0
        # Our detector measured in the organisers' Gazebo world (27 Nov, gazebo/cam_test.py,
        # perception/small_marker.py): hover 30/30 frames at 15-30 m, 25/30 at 35 m, no false
        # detections; capped at 0.95 per detector run (shadows, motion blur, trees).
        DETECT_CURVE = [(10.0, 0.95), (30.0, 0.95), (35.0, 0.80), (40.0, 0.0)]
        MAX_DETECT_ALT = 40.0
        # Measured on the Jetson Orin Nano Super, 28 Nov (docs/PERCEPTION.md): the detector runs at
        # ~28 fps under full onboard load, so the 10 Hz camera is the limit; geolocation error
        # 0.1-0.3 m hovering, ~1 m moving. Before/after benchmark: results/bench_20261128/.
        DETECT_RATE_HZ = float(_os.environ.get("UAVX_DETECT_HZ", "10"))
        GEO_ERR_M = float(_os.environ.get("UAVX_GEOERR", "1.0"))
        BASE_ALT = float(_os.environ.get("UAVX_BASEALT", "25"))   # manual: 15-25 m; 22-28 m = wider swath, same detection
        ALT_STEP = float(_os.environ.get("UAVX_ALTSTEP", "0.8"))   # separation is horizontal (R_SAFE); layers only spread
        # 29 Nov: 12 m/s (was 10). Report time ~250 -> ~210 s, passes equal or better in every test
        # (seeds 0-39, fresh 40-79, all stress conditions; docs/SWARM_FINAL.md). An ArduCopter cruise
        # speed; the Gazebo client sets WPNAV_SPEED from it. Detection: ~1.2 m between 10 Hz frames.
        CRUISE_SPEED = float(_os.environ.get("UAVX_SPEED", "12"))
        RANDOM_TARGETS = (10, 3, 30.0, 1800.0)             # 10 sites: a few at the start, the last at 30 min
        HIDDEN_TARGETS = []
        # the last site appears at 30 min; one more full sweep after it, then recall
        SEARCH_DURATION = float(_os.environ.get("UAVX_DURATION", "2500"))
        SCENARIO = [(400.0, "fail", "hard"), (900.0, "radio", 20.0), (1300.0, "battery_sag", 40.0)]
        # judges' parameters (params.yaml): battery, separation
        DRAIN_CRUISE = 100.0 / (60.0 * PARAMS["T_MAX_BATTERY"])
        DRAIN_HOVER = DRAIN_CRUISE                         # conservative: hover is not cheaper
        R_SAFE = float(_os.environ.get("UAVX_RSAFE", PARAMS["R_SAFE"]))
        MIN_SEPARATION = R_SAFE
        NEAR_MISS_M = R_SAFE
        EMERGENCY_KEEPOUT = R_SAFE + 5.0
        CONSTRAINTS = dict(CONSTRAINTS, min_separation_m=R_SAFE)
        APRON_CONTROL = True
        RTH_MARGIN = 8.0                                   # covers waiting for the apron
        PRESUME_DEAD = "battery"
        # Organisers (Prof. Sujit PB, 28 Nov): "There is no priority in tasks." Off; UAVX_PRIORITY=1 to test.
        PRIORITY_TASKS = _os.environ.get("UAVX_PRIORITY", "0") == "1"
        STABLE_LANES = True
        # Shadow search on by default (best in the 110-run benchmark; its only cost was slower
        # priority response, and there are no priority tasks). UAVX_SHADOW=0 turns it off.
        SHADOW_AFTER_S = float(_os.environ.get("UAVX_SHADOW", "300")) or None
        SHADOW_MAX_S = float(_os.environ.get("UAVX_SHADOWMAX", "500")) or None
        GOSSIP = _os.environ.get("UAVX_GOSSIP", "1") == "1"
        EARLY_SWAP_S = float(_os.environ.get("UAVX_EARLYSWAP", "0")) or None
        SEARCH_SPARES = int(_os.environ.get("UAVX_SPARES", "1"))
        SHADOW_PROOF_S = float(_os.environ.get("UAVX_SHADOWPROOF", "240"))
        # Battery swaps are allowed with "a realistic swap time" (organisers, 28 Nov). 120 s: land and
        # disarm, a person swaps the pack, power-up, GPS/EKF re-lock and pre-arm checks.
        SWAP_TIME = float(_os.environ.get("UAVX_SWAP", "120"))
        CHECKIN_S = float(_os.environ["UAVX_CHECKIN"]) if _os.environ.get("UAVX_CHECKIN") else None
        RELIEF_AHEAD = _os.environ.get("UAVX_RELIEF", "1") == "1"
        RELIEF_LEAD_S = float(_os.environ.get("UAVX_RELIEFLEAD", "30"))
        RELIEF_ROTATE = _os.environ.get("UAVX_ROTATE", "0") == "1"
        ROT_BAT = float(_os.environ.get("UAVX_ROTBAT", "80"))
        ROT_GAP_S = float(_os.environ.get("UAVX_ROTGAP", "0"))
        ROT_KEEP = int(_os.environ.get("UAVX_ROTKEEP", "0"))
        PASS_CIRCULATION = _os.environ.get("UAVX_CIRC", "1") == "1"
        RELIEVED_RETASKABLE = _os.environ.get("UAVX_RETASK", "1") == "1"
        # lost-link return: a searcher silent this long flies back toward the GCS. 300 s sent
        # far-strip searchers (out of contact most of the time by design) on ~1 km check-in trips
        # several times per sortie; battery RTH and the GCS battery bound already cover a lost link.
        LOST_LINK_ABORT = float(_os.environ.get("UAVX_ABORT", "900"))
        PRIORITY_DEADLINE = float(_os.environ.get("UAVX_PDEADLINE", "120")) or None
        MULE_LINGER_S = float(_os.environ.get("UAVX_LINGER", "0")) or None
        MULE_DEFER_S = float(_os.environ.get("UAVX_MULEDEFER", "0")) or None
        MULE_DEFER_MIN_D = float(_os.environ.get("UAVX_MULEDEFER_D", "0"))
        # Span push on by default (28 Nov): 195/200 vs 192/200 on seeds 0-19, 388/400 over seeds 0-39
        # with shadow on; report time unchanged. UAVX_SPANPUSH=0 turns it off.
        SPAN_PUSH = _os.environ.get("UAVX_SPANPUSH", "1") == "1"
        PASS_RESUME = _os.environ.get("UAVX_RESUME", "0") == "1"
        SHADOW_MET_ALIVE = _os.environ.get("UAVX_METALIVE", "0") == "1"
        EMERGENCY_SEP = _os.environ.get("UAVX_EMSEP", "1") == "1"
        SPAN_GOSSIP = _os.environ.get("UAVX_SPANGOSSIP", "0") == "1"
        PASS_CREDIT = _os.environ.get("UAVX_CREDIT", "0") == "1"
        IF_LOST = int(_os.environ.get("UAVX_IFLOST", "2"))     # 1: only with no standby in contact, 2: always
        IF_LOST_LATE_S = float(_os.environ.get("UAVX_IFLATE", "60"))
        AVOID_GUARD = int(_os.environ.get("UAVX_AVOIDGUARD", "2"))
        AVOID_GUARD_M = float(_os.environ.get("UAVX_AGM", "1.5"))
        VSEP_GUARD = _os.environ.get("UAVX_VSEP", "1") == "1"
        KEEP_LAND = _os.environ.get("UAVX_KEEPLAND", "1") == "1"
        DEAF_GUARD = _os.environ.get("UAVX_DEAF", "1") == "1"
        # contact points within radio range of the GCS but clear of the pads
        # 27/28 Nov: the old slots, (-615, +-42) at cruise height (22-32 m), were 49-52 m from the
        # GCS antenna in 3-D: at or past R_COMM, and always in the degraded band (> 0.8 R_COMM), so
        # a mule could hover there for minutes without getting its imagery through. The slots now
        # sit 34 m from the antenna on the ground plane, >= 21 m from every pad, and the mule
        # descends to MULE_ALT over them (3-D distance ~36 m, inside the clean band).
        if _os.environ.get("UAVX_MULEFIX", "1") == "1":
            MULE_SLOTS = [(-625.0, 32.0), (-625.0, -32.0)]
            MULE_ALT = 15.0
        else:
            MULE_SLOTS = [(-615.0, 42.0), (-615.0, -42.0)]
        # A shorter radio (params.yaml R_COMM < ~45 m) puts those slots past the clean band, or out of
        # range (R_COMM 30: 36 m > 30 m, reports only arrived on landing). Then the mules use two
        # closer, lower slots west of the GCS on the open apron: 21 m+ from every pad, R_SAFE + 2 m
        # apart, ~23 m from the antenna at R_SAFE 20 (clean band down to R_COMM ~29 m). 12 m high, not
        # lower: every cruise layer (25-31 m) stays < R_SAFE above a mule there, so the R_SAFE hold
        # keeps a second mule from flying over it and then descending onto it (seen at 8 m, rc30
        # combined seed 41: 19.8 m). UAVX_MULEADAPT=0 turns this off.
        if (MULE_ALT and _os.environ.get("UAVX_MULEADAPT", "1") == "1"
                and _os.environ.get("UAVX_MULEFIX", "1") == "1"):
            _sx, _sy = MULE_SLOTS[0]
            _d3 = ((_sx - GCS_POS[0]) ** 2 + (_sy - GCS_POS[1]) ** 2 + (MULE_ALT - GCS_POS[2]) ** 2) ** 0.5
            if _d3 > 0.8 * COMM_RANGE:
                _half = max(11.0, ((R_SAFE or 20.0) + 2.0) / 2.0)
                MULE_SLOTS = [(GCS_POS[0] - 18.0, _half), (GCS_POS[0] - 18.0, -_half)]
                MULE_ALT = 12.0
        if FENCE_RECTS and MULE_ALT and _os.environ.get("UAVX_MULEFIX", "1") == "1":
            MULE_SLOTS, MULE_ALT = _fence_slots(COMM_RANGE, R_SAFE or 20.0, GCS_POS, PADS, NUM_UAVS, FENCE_RECTS)
            # very short radio (R_COMM < 32 m): the only slots in reach are on the apron itself, among the
            # pads, and a UAV can be pinned in the fence corner by a cleared UAV that never yields (R_COMM 30,
            # gcs_blackout seed 44: 18 m for 190 s). Then right of way only on final descent / climb-out.
            APRON_FINAL_ONLY = (_os.environ.get("UAVX_APRONFINAL", "1") == "1"
                                and any(x < FENCE_RECTS[0][0] for x, _ in MULE_SLOTS))
        ARM_R0 = 0.7 * COMM_RANGE
        ARM_SPACING = 0.8 * COMM_RANGE
        ARM_SPACING_MIN = 0.6 * COMM_RANGE
        ARM_SPACING_MAX = 0.9 * COMM_RANGE
        ARM_MIN_SPACING = min(20.0, 0.4 * COMM_RANGE)

    # --- strategy and chain geometry, decided from the geometry -----------------
    # The wiper chain is chosen whenever it can be spaced (inside the radio range,
    # ARM_SPACING_MIN..ARM_SPACING_MAX) to reach every corner of the area from the
    # GCS; otherwise independent lanes search and only the reports are late.
    # Spacing is the smallest that still reaches the far corner (tighter = a
    # stronger radio link); altitude layers follow the rank (5 m apart).
    # UAVX_SPACING / UAVX_BASEALT override.
    import math as _m
    _xmin, _xmax, _ymin, _ymax = SEARCH_AREA
    _far = max(_m.hypot(x - GCS_POS[0], y - GCS_POS[1])
               for x in (_xmin + FENCE_MARGIN, _xmax - FENCE_MARGIN)
               for y in (_ymin + FENCE_MARGIN, _ymax - FENCE_MARGIN))
    _fp = MAX_DETECT_ALT * _m.tan(_m.radians(CAMERA_HFOV_DEG / 2))     # footprint radius at the top rank
    if "UAVX_SPACING" not in _os.environ:
        _need = (_far - ARM_R0 - _fp) / max(1, NUM_UAVS - 1) + 1.0
        ARM_SPACING = min(ARM_SPACING_MAX, max(ARM_SPACING_MIN, _need))
    _reach = ARM_R0 + (NUM_UAVS - 1) * ARM_SPACING + _fp
    if SEARCH_MODE == "auto":
        SEARCH_MODE = "arm" if _reach >= _far else "lanes"
    if SEARCH_MODE == "arm" and "UAVX_BASEALT" not in _os.environ:
        BASE_ALT = 35.0
        ALT_STEP = min(5.0, (MAX_DETECT_ALT - BASE_ALT) / max(1, NUM_UAVS - 1))

    # The run must outlast the search by enough time to recall and land the fleet.
    MAX_TIME = SEARCH_DURATION + 400.0
    CONSTRAINTS = dict(CONSTRAINTS, fleet_landed_by_s=SEARCH_DURATION + 250.0)
