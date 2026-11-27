"""One ArduCopter in the organisers' uavsim, driven over MAVLink (pymavlink).

Fair play (manual section 8): only the drone's own autopilot telemetry and the
manifest are used. Positions are converted between the world frame our swarm
code uses (ENU metres from the forest centre: x east, y north, z up) and the
autopilot's LOCAL_POSITION_NED (home = forest centre, so north = y, east = x,
down = -z). RTL is never used: home is the forest centre (manual section 1).
"""

import math
import threading
import time

from pymavlink import mavutil

M = mavutil.mavlink
POS_ONLY = 0b110111111000          # SET_POSITION_TARGET_LOCAL_NED: position only
POS_YAW = 0b100111111000           # position + yaw


class Drone:
    def __init__(self, vehicle, log=print):
        """vehicle: one entry of manifest["vehicles"]."""
        self.name = vehicle["name"]
        self.sysid = vehicle["sysid"]
        self.spawn = tuple(vehicle["spawn"]["enu"][:3])
        self.url = vehicle["endpoints"]["mavlink"]
        self.log = log
        self.m = mavutil.mavlink_connection(self.url, source_system=250, source_component=191)
        self.pos = None             # ENU (x, y, z) from LOCAL_POSITION_NED
        self.vel = (0.0, 0.0, 0.0)  # ENU
        self.yaw = 0.0              # ENU heading of travel axis (rad, from ATTITUDE)
        self.att = (0.0, 0.0, 0.0)  # roll, pitch, yaw (NED, rad)
        self.battery = None         # % (SYS_STATUS), if the SITL reports it
        self.armed = False
        self.mode = None
        self.t_boot = 0.0           # autopilot time (s) of the newest telemetry = sim time
        self.statustext = []
        self.last_rx = time.time()
        self.cmd_mode = None        # last mode WE asked for (to spot an outside takeover)
        self._stop = False
        self._lock = threading.Lock()
        self.m.wait_heartbeat(timeout=60)
        if self.m.target_system != self.sysid:
            raise RuntimeError(f"{self.name}: heartbeat from sysid {self.m.target_system}, "
                               f"manifest says {self.sysid}")
        for msg_id, hz in ((M.MAVLINK_MSG_ID_LOCAL_POSITION_NED, 10), (M.MAVLINK_MSG_ID_ATTITUDE, 10),
                           (M.MAVLINK_MSG_ID_SYS_STATUS, 2), (M.MAVLINK_MSG_ID_SYSTEM_TIME, 2)):
            self.command(M.MAV_CMD_SET_MESSAGE_INTERVAL, msg_id, 1e6 / hz, wait=False)
        self._rx = threading.Thread(target=self._reader, daemon=True)
        self._rx.start()

    # ------------------------------------------------------------- telemetry
    def _reader(self):
        while not self._stop:
            msg = self.m.recv_match(blocking=True, timeout=0.5)
            if msg is None:
                continue
            t = msg.get_type()
            if msg.get_srcSystem() == self.sysid:
                self.last_rx = time.time()
            with self._lock:
                if t == "LOCAL_POSITION_NED":
                    self.pos = (msg.y, msg.x, -msg.z)
                    self.vel = (msg.vy, msg.vx, -msg.vz)
                    self.t_boot = msg.time_boot_ms / 1000.0
                elif t == "ATTITUDE":
                    self.att = (msg.roll, msg.pitch, msg.yaw)
                    self.yaw = math.pi / 2 - msg.yaw          # NED yaw -> ENU angle
                elif t == "SYS_STATUS" and msg.battery_remaining >= 0:
                    self.battery = float(msg.battery_remaining)
                elif t == "HEARTBEAT" and msg.get_srcSystem() == self.sysid:
                    self.armed = bool(msg.base_mode & M.MAV_MODE_FLAG_SAFETY_ARMED)
                    self.mode = mavutil.mode_string_v10(msg)
                elif t == "STATUSTEXT":
                    self.statustext.append(msg.text)
                    self.statustext = self.statustext[-30:]
                elif t == "COMMAND_ACK":
                    self._ack = (msg.command, msg.result)

    def close(self):
        self._stop = True

    # -------------------------------------------------------------- commands
    def command(self, cmd, *params, wait=True, timeout=5.0):
        p = list(params) + [0.0] * (7 - len(params))
        self._ack = None
        self.m.mav.command_long_send(self.sysid, 1, cmd, 0, *p)
        if not wait:
            return None
        t0 = time.time()
        while time.time() - t0 < timeout:
            a = getattr(self, "_ack", None)
            if a and a[0] == cmd:
                return a[1]
            time.sleep(0.05)
        return None

    def set_mode(self, mode, timeout=20.0):
        self.cmd_mode = mode
        t0 = time.time()
        while time.time() - t0 < timeout:
            self.m.set_mode(mode)
            time.sleep(0.5)
            if self.mode == mode:
                return True
        return False

    def arm(self, timeout=120.0):
        """Arm in GUIDED. Pre-arm checks fail until the EKF has settled, so retry."""
        t0 = time.time()
        while time.time() - t0 < timeout:
            if self.mode != "GUIDED":
                self.set_mode("GUIDED", timeout=5.0)
            self.command(M.MAV_CMD_COMPONENT_ARM_DISARM, 1, wait=True, timeout=3.0)
            time.sleep(1.0)
            if self.armed:
                return True
        return False

    def takeoff(self, alt):
        """alt: metres above the pad (the apron is level with home)."""
        return self.command(M.MAV_CMD_NAV_TAKEOFF, 0, 0, 0, float("nan"), 0, 0, alt)

    def set_speed(self, mps):
        self.command(M.MAV_CMD_DO_CHANGE_SPEED, 1, mps, -1, wait=False)

    def goto_enu(self, x, y, z, yaw_enu=None):
        """Guided position target, world ENU (z = height above the home elevation)."""
        mask = POS_ONLY if yaw_enu is None else POS_YAW
        yaw_ned = 0.0 if yaw_enu is None else math.pi / 2 - yaw_enu
        self.m.mav.set_position_target_local_ned_send(
            0, self.sysid, 1, M.MAV_FRAME_LOCAL_NED, mask,
            y, x, -z, 0, 0, 0, 0, 0, 0, yaw_ned, 0)

    def gimbal_down(self):
        """Camera straight down (manual section 5.2)."""
        self.m.mav.command_long_send(self.sysid, 1, M.MAV_CMD_DO_MOUNT_CONTROL, 0,
                                     -90, 0, 0, 0, 0, 0, M.MAV_MOUNT_MODE_MAVLINK_TARGETING)

    def land_here(self):
        return self.set_mode("LAND")

    def set_param(self, name, value):
        self.m.mav.param_set_send(self.sysid, 1, name.encode(), float(value),
                                  M.MAV_PARAM_TYPE_REAL32)

    # ------------------------------------------------------------------ util
    def dist_to(self, x, y, z=None):
        if self.pos is None:
            return math.inf
        d2 = (self.pos[0] - x) ** 2 + (self.pos[1] - y) ** 2
        if z is not None:
            d2 += (self.pos[2] - z) ** 2
        return math.sqrt(d2)
