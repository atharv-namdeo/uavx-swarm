"""One-off patch: add the organiser-world profile to config.py (already applied)."""
import os

P = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                 "controllers", "swarm_supervisor", "uavx", "config.py")

BLOCK = '''    # --- the organisers' world (uavsim manual + organiser_default.yaml) -------------
    # UAVX_WORLD=organiser. Every number below is from their documents, except
    # where marked ASSUMED. UAVX_RCOMM sets the radio range: the organiser default
    # is 50 m, the technical Q&A allowed up to 100 m (test it as an explicit override).
    if _os.environ.get("UAVX_WORLD", "") == "organiser":
        PROFILE = "stage2-organiser"
        SEARCH_AREA = (-250.0, 250.0, -250.0, 250.0)       # forest, 500 x 500 m (manual section 4)
        GEOFENCE = (-390.0, 250.0, -250.0, 250.0)          # forest plus the apron the 24 pads stand on
        GCS_POS = (-365.0, 0.0, 8.0)                       # west of the forest (manual section 4)
        FENCE_MARGIN = 15.0
        COMM_RANGE = float(_os.environ.get("UAVX_RCOMM", "50"))
        RELAY_SPACING = 0.8 * COMM_RANGE
        DEGRADED_RANGE = 0.8 * COMM_RANGE
        CAMERA_HFOV_DEG = 115.0                            # 640 x 480, 2.0 rad (manual section 7)
        CAMERA_ASPECT = 480.0 / 640.0
        # measured detection table (manual section 9): 15-30 m reliable, 35 m poor, none above
        DETECT_CURVE = [(10.0, 0.95), (30.0, 0.95), (35.0, 0.40), (40.0, 0.0)]
        MAX_DETECT_ALT = 40.0
        BASE_ALT = 12.0                                    # trees reach 6.5 m: stay >= 10 m above ground
        ALT_STEP = min(5.0, (30.0 - BASE_ALT) / max(1, NUM_UAVS - 1))
        RANDOM_TARGETS = (10, 3, 30.0, 1800.0)             # 10 sites: a few at the start, the last at 30 min
        HIDDEN_TARGETS = []
        SEARCH_DURATION = float(_os.environ.get("UAVX_DURATION", "2000"))
        SCENARIO = [(400.0, "fail", "hard"), (900.0, "radio", 20.0), (1300.0, "battery_sag", 40.0)]
        ARM_R0 = 0.7 * COMM_RANGE
        ARM_SPACING = 0.8 * COMM_RANGE
        ARM_SPACING_MIN = 0.6 * COMM_RANGE
        ARM_SPACING_MAX = 0.9 * COMM_RANGE
        ARM_MIN_SPACING = min(20.0, 0.4 * COMM_RANGE)

'''
MARKER = "    # --- strategy and chain geometry, decided from the geometry"
c = open(P).read()
assert MARKER in c and "stage2-organiser" not in c
open(P, "w").write(c.replace(MARKER, BLOCK + MARKER, 1))
print("organiser profile added")
