"""UAV-X swarm in the organisers' uavsim (Gazebo + ArduPilot SITL). Run inside the container:

    source /opt/ros/humble/setup.bash
    UAVX_PROFILE=stage2 UAVX_WORLD=organiser python3 /ace/gazebo/swarm_client.py [--duration S]

The planner (uavx.gcs.SearchStation), the onboard logic (uavx.agent), the
separation/apron logic and the radio model (uavx.comms) are the SAME code the
Python benchmark runs (tools/org_categories.py). What changes:

  * positions, velocities, attitude: each drone's own MAVLink telemetry;
  * time: the autopilots' clock (lock-step with Gazebo = sim time);
  * motion: the agent's next kinematic step, LOOK_S ahead, is sent as a GUIDED
    position setpoint; take-off = arm + NAV_TAKEOFF; landing = LAND over the pad;
  * a critical fault (scripted disturbance) = LAND where it is;
  * detection: the drone's real camera through perception.geo.ArucoGeolocator
    (no simulator truth: fair-play rule 2);
  * the inter-UAV / GCS radio link stays our model (comms.Network), as the
    organisers leave the link to the teams.
Only the manifest, telemetry and camera images are read. Never RTL.

Output: results/gazebo_runs/<UTC>/ events.log, results.json, detections/*.jpg
"""

import argparse
import datetime
import json
import math
import os
import sys
import threading
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
# order matters: uavx_sim/perception/ (the ArUco package) must win over
# controllers/swarm_supervisor/perception.py (the Webots person counter), else
# `from perception.geo import ...` fails before the first take-off
sys.path.insert(0, os.path.join(ROOT, "controllers", "swarm_supervisor"))
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)
os.environ.setdefault("UAVX_PROFILE", "stage2")
os.environ.setdefault("UAVX_WORLD", "organiser")

ap = argparse.ArgumentParser()
ap.add_argument("--manifest", default="/tmp/uavsim/rescue/manifest.json")
ap.add_argument("--duration", type=float, default=None, help="search duration (s), default config")
ap.add_argument("--no-faults", action="store_true", help="(default) no scripted disturbances")
ap.add_argument("--faults", action="store_true", help="run OUR scripted test disturbances (dev only;"
                " never for judging: the organisers inject their own)")
ap.add_argument("--no-camera", action="store_true", help="flight test without perception")
ap.add_argument("--panel-port", type=int, default=8765, help="operator panel (0 = off)")
ap.add_argument("--script", default=None, help="JSON list of [t, kind, arg] disturbances (overrides config)")
ARGS = ap.parse_args()
MAN = json.load(open(ARGS.manifest))
os.environ.setdefault("UAVX_N", str(len(MAN["vehicles"])))
if ARGS.duration:
    os.environ["UAVX_DURATION"] = str(ARGS.duration)

from uavx import agent as A            # noqa: E402
from uavx import config as C           # noqa: E402
from uavx.sim import SwarmSim          # noqa: E402
from mav import Drone                  # noqa: E402

LOOK_S = 3.0             # setpoint = where the kinematic model would be this far ahead
SEND_EVERY = 0.4         # s wall between setpoints per drone
LAND_R = 1.0             # m: over the pad -> LAND
TELEMETRY_LOST_S = 10.0  # s wall without a packet from one drone while others talk -> lost
FENCE_SAFE_M = 5.0       # m: a setpoint and the straight path to it stay this far inside the geofence
AP_ACCEL = 2.5           # m/s^2: WPNAV_ACCEL set on every drone (ArduPilot's acceleration/braking limit)
SEP_BRAKE = 1.5          # m/s^2: braking budget assumed when closing on another drone (margin under AP_ACCEL)
SEP_FLOOR_M = 1.0        # m: a drone may close in only as fast as it can still stop R_SAFE + this away
SAFE_RING = [(1.0, 0.0), (-1.0, 0.0), (0.0, 1.0), (0.0, -1.0), (0.7, 0.7), (0.7, -0.7), (-0.7, 0.7), (-0.7, -0.7)]


def _safe(x, y, m=FENCE_SAFE_M):
    """At least m inside the fence (union of FENCE_RECTS) in every direction."""
    return A.in_fence(x, y) and all(A.in_fence(x + m * dx, y + m * dy) for dx, dy in SAFE_RING)


def _path_safe(a, b):
    """The straight path a -> b (what the autopilot flies) stays safe; a itself is not checked."""
    n = max(2, int(math.hypot(b[0] - a[0], b[1] - a[1]) / 2.0) + 1)
    return all(_safe(a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n) for k in range(1, n + 1))


def _brake_limit(real, sp, neigh):
    """Never close in on another airborne drone faster than this drone could still stop R_SAFE + SEP_FLOOR_M from
    it (2 Dec, organisers' Gazebo: a UAV flying out to its strip crossed three searchers at 9-13 m). The planner's
    separation rules assume a UAV stops at once; ArduPilot needs ~4 s and 20-30 m at 10-12 m/s. Each drone may
    use its share of the gap (half: the other one brakes too; all of it towards a failsafe descent, which cannot
    manoeuvre) at SEP_BRAKE; ArduPilot flies at about sqrt(2 AP_ACCEL s) towards a setpoint s metres ahead, so the
    setpoint's component towards the other drone is capped at SEP_BRAKE * share * gap / AP_ACCEL. Sideways and
    away moves are untouched, so the planner's side-step still works; at R_SAFE + SEP_FLOOR_M nothing closes."""
    mx, my = sp[0] - real[0], sp[1] - real[1]
    floor = C.R_SAFE + SEP_FLOOR_M
    scale = 1.0                                         # alternative: shorten the whole move by this factor
    for _ in range(2):                                  # a second pass for moves trimmed against two drones
        for (ox, oy, oz), falling in neigh:
            dz = abs(oz - real[2])
            if dz >= floor:
                continue
            dx, dy = ox - real[0], oy - real[1]
            d = math.hypot(dx, dy)
            if d < 1e-6 or d > 150.0:
                continue
            ux, uy = dx / d, dy / d
            comp = mx * ux + my * uy
            gap = d - math.sqrt(floor * floor - dz * dz)
            s_max = max(0.0, (1.0 if falling else 0.5) * gap * SEP_BRAKE / AP_ACCEL)
            if comp > s_max:
                c0 = (sp[0] - real[0]) * ux + (sp[1] - real[1]) * uy
                if c0 > 1e-9:
                    scale = min(scale, s_max / c0)
                mx, my = mx - (comp - s_max) * ux, my - (comp - s_max) * uy
    return (real[0] + mx, real[1] + my, sp[2]), scale


def _detour(real, aim):
    """No look-ahead path stays FENCE_SAFE_M inside the fence, e.g. leaving a pad 6 m from the apron's side edge
    for a strip that lies at an angle (2 Dec Gazebo run: UAV1 hovered over its pad for 400 s, because clamping its
    own position, already inside, gave back the same point). Take the short safe step that gets closest to the
    look-ahead point `aim` (from a pad: east along the apron first). None gets closer (e.g. holding on purpose):
    None, and the caller steps inward as before."""
    d0 = math.hypot(aim[0] - real[0], aim[1] - real[1])
    best = None
    for r in (6.0, 3.0, 1.5):
        for k in range(24):
            a = 2.0 * math.pi * k / 24
            p = (real[0] + r * math.cos(a), real[1] + r * math.sin(a))
            if _path_safe(real, p):
                d = math.hypot(aim[0] - p[0], aim[1] - p[1])
                if best is None or d < best[0]:
                    best = (d, p)
    return best[1] if best is not None and best[0] < d0 - 0.5 else None


class GzUav(A.Uav):
    """The onboard logic of agent.Uav; motion is delegated to ArduPilot."""

    def __init__(self, uid, battery, drone):
        super().__init__(uid, battery)
        self.drone = drone
        self.setpoint = None
        self.phase = "ground"            # ground | arming | takeoff | air | landing | down
        self.vel = (0.0, 0.0, 0.0)

    def _fly_to(self, target, dt):
        real = list(self.pos)
        sp = aim = None
        # The kinematic model may slide along the fence line and its look-ahead chord may cut the corner between
        # the corridor and the apron (organisers' 30 Nov fence); a real autopilot then strays a metre or two
        # outside. Shorten the look-ahead until the straight path stays FENCE_SAFE_M inside; else take a short
        # safe step towards the look-ahead point (_detour); else step inward.
        for look in (LOOK_S, 1.5, 0.6):
            self.pos = list(real)
            super()._fly_to(target, look)        # kinematic look-ahead incl. separation rules
            cand = tuple(self.pos)
            aim = aim or cand
            if not C.FENCE_RECTS or _path_safe(real, cand):
                sp = cand
                break
        if sp is None:
            p = _detour(real, aim)
            x, y = p if p is not None else A.clamp_to_fence(real[0], real[1], FENCE_SAFE_M)
            sp = (x, y, cand[2])
        if C.R_SAFE and getattr(self, "neigh", None):
            lim, k = _brake_limit(real, sp, self.neigh)
            if k < 1.0 and C.FENCE_RECTS and not _path_safe(real, lim):
                # the trimmed move would leave the fence-safe path: shorten along the checked path instead
                lim = (real[0] + (sp[0] - real[0]) * k, real[1] + (sp[1] - real[1]) * k, sp[2])
            sp = lim
        self.setpoint = (sp, tuple(target))
        self.pos = real
        sp = math.hypot(self.vel[0], self.vel[1])
        self.moving = sp > 0.2 * C.CRUISE_SPEED
        if sp > 1.0:
            self.heading = math.atan2(self.vel[1], self.vel[0])


class GazeboSwarm(SwarmSim):
    def __init__(self, drones, cams, out_dir, **kw):
        self.drones, self.cams, self.out_dir = drones, cams, out_dir
        super().__init__(log=self._log_line, **kw)
        self.uavs = [GzUav(i + 1, C.INITIAL_BATTERY[i], d) for i, d in enumerate(drones)]
        for u in self.uavs:
            u.log = self.log
        from uavx.metrics import Metrics
        self.metrics = Metrics(self)     # rebuilt over the Gazebo-backed UAVs
        self.search = {}                 # no simulator truth in Gazebo
        self.reports = []
        from perception.geo import ArucoGeolocator, MarkerTracker
        self.geo = ArucoGeolocator()
        self.trackers = {u.id: MarkerTracker(max_spread_m=8.0) for u in self.uavs}
        self._last_send = {}
        self._cam_clock = 0.0

    def _log_line(self, msg):
        print(msg, flush=True)
        with open(os.path.join(self.out_dir, "events.log"), "a") as f:
            f.write(msg + "\n")

    def _collision_avoidance(self):
        """The planner's separation rules, then each airborne UAV is told where the other airborne drones are, for
        the braking limit on its setpoints (_brake_limit)."""
        super()._collision_avoidance()
        air = [u for u in self.uavs if u.airborne and u.status != A.FAILED]
        for u in self.uavs:
            u.neigh = ([(tuple(o.pos), o.status == A.EMERGENCY) for o in air if o is not u] if u in air else [])

    # ------------------------------------------- a drone taken away from us
    def watchdog(self):
        """A drone the organisers cut off outside our software is a UAV failure to
        the swarm: disarmed in the air (motors cut / crash), switched out of GUIDED
        by someone else, or no telemetry for TELEMETRY_LOST_S while the others still
        talk. It is handed to the same fault path as a scripted failure, so the GCS
        reassigns its strips exactly as in the benchmark."""
        now_wall = time.time()
        alive_rx = [d.last_rx for d in self.drones]
        for u in self.uavs:
            d = u.drone
            if u.phase != "air" or u.status not in (A.ACTIVE, A.RTH) or getattr(u, "taken", False):
                continue
            why = None
            if not d.armed:
                why = "disarmed in the air"
            elif d.mode not in (None, "GUIDED") and d.mode != d.cmd_mode:
                why = f"switched to {d.mode} from outside"
            elif now_wall - d.last_rx > TELEMETRY_LOST_S and max(alive_rx) > now_wall - 2.0:
                why = f"no telemetry for {now_wall - d.last_rx:.0f}s"
            if why:
                u.taken = True
                self.log(f"WATCHDOG: UAV{u.id} {why} -> treated as a UAV failure")
                self.inject_failure(u.id, hard=True)
                u.phase = "down"

    # ---------------------------------------------------------- telemetry in
    def sync(self):
        for u in self.uavs:
            d = u.drone
            if d.pos is None:
                continue
            u.vel = d.vel
            if not d.armed and d.pos[2] < 1.0 and u.phase in ("landing", "down", "ground"):
                px, py, pz = A.pad_position(u.id)
                if u.status == A.EMERGENCY or u.phase == "down":
                    u.pos = [d.pos[0], d.pos[1], C.PAD_Z]          # failsafe landing where it was
                elif math.hypot(d.pos[0] - px, d.pos[1] - py) < 3.0:
                    u.pos = [px, py, pz]                            # on its pad: the agent sees it landed
                else:
                    u.pos = list(d.pos)
            else:
                u.pos = list(d.pos)

    # ------------------------------------------------------- detection (camera)
    def _detect(self, now, dt):
        if not self.cams:
            return
        self._cam_clock += dt
        if self._cam_clock < 1.0 / C.DETECT_RATE_HZ:
            return
        self._cam_clock = 0.0
        from perception.geo import Pose
        for u in self.uavs:
            if u.status not in (A.ACTIVE, A.RTH) or u.pos[2] < 8.0:
                continue
            frame = self.cams.latest(u.drone.name)
            if frame is None:
                continue
            t_img, img = frame
            x, y, z = u.drone.pos
            roll, pitch, yaw = u.drone.att
            pose = Pose(t=t_img, pos=(y, x, -z), roll=roll, pitch=pitch, yaw=yaw)
            for q in self.geo.process(img, pose):
                est = self.trackers[u.id].add(q)
                if est is None or not est["consistent"]:
                    continue
                pid = f"M{q.marker_id}"
                if pid in u.det:
                    continue
                n_, e_, _ = est["pos"]
                u.det[pid] = {"t": now, "x": e_, "y": n_, "next": now, "prio": 1}
                self.log(f"UAV{u.id}: detected marker {q.marker_id} at ({e_:.1f}, {n_:.1f})"
                         f" from {u.pos[2]:.0f} m")
                if est["jpeg"]:
                    with open(os.path.join(self.out_dir, "detections", f"{pid}_uav{u.id}_{now:.0f}s.jpg"),
                              "wb") as f:
                        f.write(est["jpeg"])
                self.reports.append({"marker": q.marker_id, "uav": u.id, "t_detect": round(now, 1),
                                     "enu": [round(e_, 2), round(n_, 2)], "alt": round(u.pos[2], 1)})

    # ---------------------------------------------------------- commands out
    def actuate(self):
        wall = time.time()
        for u in self.uavs:
            d = u.drone
            if d.pos is None:
                continue
            want_air = u.status in (A.ACTIVE, A.RTH)
            if u.status == A.EMERGENCY and u.phase not in ("down",):
                if d.armed:
                    d.land_here()
                u.phase = "down"
                continue
            if u.phase == "ground" and want_air:
                u.phase = "arming"
                threading.Thread(target=self._launch, args=(u,), daemon=True).start()
                continue
            if u.phase in ("arming", "takeoff", "down"):
                continue
            if u.phase == "landing":
                if not d.armed and d.pos[2] < 1.0:
                    u.phase = "ground"
                continue
            if u.phase == "air" and u.setpoint is not None:
                (sx, sy, sz), (tx, ty, tz) = u.setpoint
                px, py, _ = A.pad_position(u.id)
                over_pad = math.hypot(d.pos[0] - px, d.pos[1] - py) < LAND_R
                if (u.status == A.RTH and over_pad and abs(tx - px) < 0.5 and abs(ty - py) < 0.5
                        and u.apron_ok):
                    d.land_here()
                    u.phase = "landing"
                    continue
                if wall - self._last_send.get(u.id, 0.0) >= SEND_EVERY:
                    self._last_send[u.id] = wall
                    d.goto_enu(sx, sy, max(sz, 3.0))

    def _launch(self, u):
        d = u.drone
        if not d.arm(timeout=120.0):
            self.log(f"UAV{u.id}: ARM FAILED {d.statustext[-3:]}")
            u.phase = "ground"
            return
        d.set_speed(C.CRUISE_SPEED)
        d.takeoff(u.cruise_alt)
        u.phase = "takeoff"
        t0 = time.time()
        while d.pos[2] < u.cruise_alt - 1.5 and time.time() - t0 < 300:
            time.sleep(0.2)
        d.gimbal_down()
        u.phase = "air"


class Cameras:
    """One ROS 2 subscriber per drone; keeps only the newest frame."""

    def __init__(self, vehicles):
        import rclpy
        from rclpy.node import Node
        from rclpy.qos import qos_profile_sensor_data
        from sensor_msgs.msg import Image
        from ros_image import image_to_bgr
        self._conv = image_to_bgr
        rclpy.init()
        self.node = Node("ace_swarm_client")
        self.frames = {}
        for v in vehicles:
            topic = [s["ros"]["topic"] for s in v["capabilities"]["sensors"] if s["kind"] == "camera.rgb"][0]
            self.node.create_subscription(Image, topic, self._cb(v["name"]), qos_profile_sensor_data)
        threading.Thread(target=rclpy.spin, args=(self.node,), daemon=True).start()

    def _cb(self, name):
        def cb(msg):
            self.frames[name] = msg
        return cb

    def latest(self, name):
        msg = self.frames.get(name)
        if msg is None:
            return None
        return msg.header.stamp.sec + msg.header.stamp.nanosec * 1e-9, self._conv(msg)


def main():
    vehicles = MAN["vehicles"]
    assert len(vehicles) == C.NUM_UAVS, (len(vehicles), C.NUM_UAVS)
    stamp = datetime.datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
    out_dir = os.path.join(ROOT, "results", "gazebo_runs", stamp)
    os.makedirs(os.path.join(out_dir, "detections"), exist_ok=True)
    print(f"profile {C.PROFILE}: {C.NUM_UAVS} UAVs ({C.SEARCH_SPARES} standby), R_COMM {C.COMM_RANGE:.0f} m, "
          f"R_SAFE {C.R_SAFE:.0f} m, search {C.SEARCH_DURATION:.0f} s -> {out_dir}", flush=True)
    C.PAD_LIST = [tuple(v["spawn"]["enu"][:2]) for v in vehicles]      # the real pads, from the manifest
    drones = [Drone(v) for v in vehicles]
    for d in drones:
        while d.pos is None:
            time.sleep(0.2)
        d.set_param("WPNAV_SPEED", C.CRUISE_SPEED * 100.0)
        d.set_param("WPNAV_ACCEL", 250.0)
    cams = None if ARGS.no_camera else Cameras(vehicles)
    script = [tuple(e) for e in json.load(open(ARGS.script))] if ARGS.script else None
    sim = GazeboSwarm(drones, cams, out_dir, scenario=(ARGS.faults or script is not None) and not ARGS.no_faults, script=script)
    if ARGS.panel_port:
        from uavx.control import ControlPanel
        sim.control = ControlPanel(port=ARGS.panel_port, host="0.0.0.0").start()
        print(f"operator panel: http://localhost:{ARGS.panel_port}", flush=True)
    t_zero = max(d.t_boot for d in drones)
    wall_zero = time.time()
    last_print = 0.0
    while not sim.done:
        now = max(d.t_boot for d in drones) - t_zero
        sim.sync()
        while sim.t + C.DT <= now and not sim.done:
            sim.step(C.DT)
            sim.sync()
        sim.watchdog()
        sim.actuate()
        if time.time() - last_print > 30.0:
            last_print = time.time()
            st = " ".join(f"{u.id}:{u.status[:3]}/{u.phase[:3]}" for u in sim.uavs)
            print(f"[t={sim.t:7.1f}] {st}  reported {len(sim.gcs.detections)}", flush=True)
        time.sleep(0.05)
    res = sim.results()
    res["gazebo_reports"] = sim.reports
    res["gcs_detections"] = sim.gcs.detections
    # timing only (for scoring after the run against the organisers' log, and the real-time factor)
    res["t_zero_autopilot_s"] = round(t_zero, 2)           # our t = 0 in autopilot (= Gazebo) time
    res["wall_s"] = round(time.time() - wall_zero, 1)
    res["rtf"] = round(sim.t / max(1e-6, time.time() - wall_zero), 3)
    res["n_drones"] = len(drones)
    with open(os.path.join(out_dir, "results.json"), "w") as f:
        json.dump(res, f, indent=1, default=str)
    print(f"done: {sim.end_reason}; {len(sim.gcs.detections)} marker(s) reported -> {out_dir}")


if __name__ == "__main__":
    main()
