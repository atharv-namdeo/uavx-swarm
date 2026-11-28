"""Jetson -> ESP32 -> ESP-NOW mesh -> G: send onboard detections over the radio.

    # live detector output piped in (one JSON line per frame, tools/jetson/live_worker.py):
    python tools/jetson/live_worker.py results/gazebo_frames | python tools/jetson/esp_bridge.py --port /dev/ttyACM0
    # the board on the 40-pin UART instead of USB (pins 8/10 = /dev/ttyTHS1 on the Orin Nano dev kit):
    ... | python tools/jetson/esp_bridge.py --port /dev/ttyTHS1
    # no detector, just check the link:  --test 5

The ESP32 runs the field-test firmware (p1.3+), whose `send <dst> <mode> <run> <seq> <n> <hex>`
command originates one frame of real bytes. Each confirmed detection becomes a 12-byte frame
on run DET_RUN (59991; MeshTrack positions use 59990), routed to G with `reroute`, at most one
every --min-gap seconds so the radio test traffic is not disturbed. G's server decodes it
(event "jetson_det"). Everything the board prints is logged to results/jetson/esp_<time>.jsonl.

Frame (little endian): u8 marker id, u8 altitude m, u16 detector ms x10, u16 geo error cm
(0xFFFF = unknown), u16 sequence, u32 Jetson unix time.
"""

import argparse
import json
import os
import struct
import sys
import threading
import time

import serial   # pyserial

DET_RUN = 59991
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def pack(det, seq):
    err = det.get("err")
    return struct.pack("<BBHHHI", int(det.get("id") or 0) & 0xFF, int(round(det.get("alt") or 0)) & 0xFF,
                       min(0xFFFF, int(round((det.get("ms") or 0) * 10))),
                       0xFFFF if err is None else min(0xFFFE, int(round(err * 100))),
                       seq & 0xFFFF, int(time.time()) & 0xFFFFFFFF)


def reader(ser, log):
    while True:
        try:
            line = ser.readline().decode("utf-8", "replace").strip()
        except serial.SerialException:
            return
        if line:
            log.write(json.dumps({"ts": round(time.time(), 3), "line": line}) + "\n")
            log.flush()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", default="/dev/ttyACM0")
    ap.add_argument("--baud", type=int, default=115200)
    ap.add_argument("--dst", default="G")
    ap.add_argument("--mode", default="reroute")
    ap.add_argument("--min-gap", type=float, default=2.0)
    ap.add_argument("--test", type=int, default=0, help="send N fake detections (id 0) instead of reading stdin")
    a = ap.parse_args()
    ser = serial.Serial(a.port, a.baud, timeout=1)
    os.makedirs(os.path.join(ROOT, "results", "jetson"), exist_ok=True)
    log = open(os.path.join(ROOT, "results", "jetson", time.strftime("esp_%Y%m%dT%H%M%S.jsonl")), "a")
    threading.Thread(target=reader, args=(ser, log), daemon=True).start()
    time.sleep(0.5)
    ser.write(b"info\n")
    seq, last = 0, 0.0
    src = ({"found": True, "id": 0, "alt": 0, "ms": 0, "err": None} for _ in range(a.test)) if a.test \
        else (json.loads(l) for l in sys.stdin if l.strip().startswith("{"))
    for det in src:
        if not det.get("found") or time.time() - last < a.min_gap:
            continue
        payload = pack(det, seq)
        cmd = f"send {a.dst} {a.mode} {DET_RUN} {seq} 1 {payload.hex()}\n"
        ser.write(cmd.encode())
        print(json.dumps({"sent": seq, "id": det.get("id"), "alt": det.get("alt"), "bytes": len(payload)}), flush=True)
        seq, last = seq + 1, time.time()
        if a.test:
            time.sleep(a.min_gap)
    time.sleep(1.0)


if __name__ == "__main__":
    main()
