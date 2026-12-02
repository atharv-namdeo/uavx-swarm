"""Fake mavutil: N kinematic ArduCopters sharing one accelerated sim clock.

Implements only what gazebo/mav.py uses: mavlink_connection(url) -> connection with
wait_heartbeat, target_system, recv_match, set_mode, mav.command_long_send,
mav.set_position_target_local_ned_send, mav.param_set_send; mode_string_v10; and the
mavlink constants it reads. Vehicles are created from $FAKE_MANIFEST (spawn per URL).
Time: sim seconds = wall seconds x $FAKE_RATE (default 5)."""
import json, math, os, queue, threading, time


class _M:
    MAV_CMD_SET_MESSAGE_INTERVAL = 511
    MAV_CMD_COMPONENT_ARM_DISARM = 400
    MAV_CMD_NAV_TAKEOFF = 22
    MAV_CMD_DO_CHANGE_SPEED = 178
    MAV_CMD_DO_MOUNT_CONTROL = 205
    MAV_MODE_FLAG_SAFETY_ARMED = 128
    MAV_FRAME_LOCAL_NED = 1
    MAV_MOUNT_MODE_MAVLINK_TARGETING = 2
    MAV_PARAM_TYPE_REAL32 = 9
    MAVLINK_MSG_ID_LOCAL_POSITION_NED = 32
    MAVLINK_MSG_ID_ATTITUDE = 30
    MAVLINK_MSG_ID_SYS_STATUS = 1
    MAVLINK_MSG_ID_SYSTEM_TIME = 2


mavlink = _M
RATE = float(os.environ.get("FAKE_RATE", "5"))
_T0 = time.time()


def sim_now():
    return (time.time() - _T0) * RATE


class _Msg:
    def __init__(self, kind, src, **kw):
        self._kind, self._src = kind, src
        self.__dict__.update(kw)

    def get_type(self):
        return self._kind

    def get_srcSystem(self):
        return self._src


def mode_string_v10(msg):
    return msg.mode_name


_TRACE = os.environ.get("FAKE_TRACE")


class _Vehicle:
    def __init__(self, sysid, spawn_enu):
        self.sysid = sysid
        e, n, u = spawn_enu
        self.ned = [n, e, -u]                  # NED: x north, y east, z down
        self.target = list(self.ned)
        self.armed, self.mode = False, "STABILIZE"
        self.speed = 10.0
        self.accel = 2.5                        # m/s^2 (WPNAV_ACCEL): a real copter cannot stop at once
        self.v_ned = (0.0, 0.0)
        self.q = queue.Queue()
        self.lock = threading.Lock()
        threading.Thread(target=self._physics, daemon=True).start()

    def _physics(self):
        last, next_tel, next_hb = sim_now(), 0.0, 0.0
        while True:
            time.sleep(0.02)
            now = sim_now()
            dt, last = now - last, now
            with self.lock:
                if self.armed:
                    if self.mode == "LAND":
                        self.target = [self.ned[0], self.ned[1], 0.0]
                    dx, dy = self.target[0] - self.ned[0], self.target[1] - self.ned[1]
                    dh = math.hypot(dx, dy)
                    # ArduPilot-like position control: head for the target at up to WPNAV_SPEED, slow down so as
                    # to stop on it (sqrt controller), and never change velocity faster than WPNAV_ACCEL. The
                    # old model changed velocity instantly and so could not show braking distance (2 Dec:
                    # 9 m separation in the organisers' Gazebo that every fake run missed).
                    vdes = min(self.speed, math.sqrt(2.0 * self.accel * dh)) if dh > 0.05 else 0.0
                    wx, wy = (dx / dh * vdes, dy / dh * vdes) if dh > 1e-6 else (0.0, 0.0)
                    vx, vy = self.v_ned
                    ddx, ddy = wx - vx, wy - vy
                    dv, lim = math.hypot(ddx, ddy), self.accel * dt
                    if dv > lim:
                        ddx, ddy = ddx / dv * lim, ddy / dv * lim
                    vx, vy = vx + ddx, vy + ddy
                    self.ned[0] += vx * dt
                    self.ned[1] += vy * dt
                    self.v_ned = (vx, vy)
                    dz = self.target[2] - self.ned[2]
                    self.ned[2] += max(-2.5 * dt, min(2.5 * dt, dz))
                    if self.mode == "LAND" and self.ned[2] > -0.05:
                        self.ned[2] = 0.0
                        self.armed = False
                        self.v_ned = (0.0, 0.0)
                if _TRACE and now >= getattr(self, "next_tr", 0.0):
                    self.next_tr = now + 0.5           # FAKE_TRACE=file: position, velocity, setpoint every 0.5 s
                    with open(_TRACE, "a") as f:
                        f.write(f"{now:.2f} {self.sysid} {self.ned[1]:.2f} {self.ned[0]:.2f} {-self.ned[2]:.2f} "
                                f"{self.v_ned[1]:.2f} {self.v_ned[0]:.2f} {self.target[1]:.2f} {self.target[0]:.2f}\n")
                if now >= next_tel:
                    next_tel = now + 0.1
                    vx, vy = getattr(self, "v_ned", (0.0, 0.0)) if self.armed else (0.0, 0.0)
                    vz = 0.0
                    self.q.put(_Msg("LOCAL_POSITION_NED", self.sysid, x=self.ned[0], y=self.ned[1], z=self.ned[2],
                                    vx=vx, vy=vy, vz=vz, time_boot_ms=int(now * 1000)))
                    self.q.put(_Msg("ATTITUDE", self.sysid, roll=0.0, pitch=0.0, yaw=0.0))
                if now >= next_hb:
                    next_hb = now + 1.0
                    self.q.put(_Msg("HEARTBEAT", self.sysid, base_mode=128 if self.armed else 0,
                                    mode_name=self.mode))
                    self.q.put(_Msg("SYS_STATUS", self.sysid, battery_remaining=-1))

    def command(self, cmd, p):
        with self.lock:
            if cmd == _M.MAV_CMD_COMPONENT_ARM_DISARM:
                self.armed = p[0] == 1 and self.mode == "GUIDED"
            elif cmd == _M.MAV_CMD_NAV_TAKEOFF and self.armed:
                self.target = [self.ned[0], self.ned[1], -float(p[6])]
            elif cmd == _M.MAV_CMD_DO_CHANGE_SPEED:
                self.speed = float(p[1])
        self.q.put(_Msg("COMMAND_ACK", self.sysid, command=cmd, result=0))


_VEH = {}
_LOCK = threading.Lock()


def _vehicle(url):
    with _LOCK:
        if not _VEH:
            man = json.load(open(os.environ["FAKE_MANIFEST"]))
            for v in man["vehicles"]:
                _VEH[v["endpoints"]["mavlink"]] = _Vehicle(v["sysid"], v["spawn"]["enu"])
        return _VEH[url]


class _Mav:
    def __init__(self, veh):
        self.v = veh

    def command_long_send(self, sysid, comp, cmd, conf, *p):
        self.v.command(cmd, p)

    def set_position_target_local_ned_send(self, t, sysid, comp, frame, mask, x, y, z, *rest):
        with self.v.lock:
            if self.v.armed and self.v.mode == "GUIDED":
                self.v.target = [x, y, z]

    def param_set_send(self, sysid, comp, name, value, ptype):
        if name in (b"WPNAV_SPEED", "WPNAV_SPEED"):
            with self.v.lock:
                self.v.speed = value / 100.0
        if name in (b"WPNAV_ACCEL", "WPNAV_ACCEL"):
            with self.v.lock:
                self.v.accel = value / 100.0


class _Conn:
    def __init__(self, url):
        self.v = _vehicle(url)
        self.mav = _Mav(self.v)
        self.target_system = 0

    def wait_heartbeat(self, timeout=None):
        self.target_system = self.v.sysid

    def recv_match(self, blocking=True, timeout=0.5):
        try:
            return self.v.q.get(timeout=timeout if blocking else 0)
        except queue.Empty:
            return None

    def set_mode(self, mode):
        with self.v.lock:
            self.v.mode = mode


def mavlink_connection(url, **kw):
    return _Conn(url)
