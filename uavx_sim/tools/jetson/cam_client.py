"""Runs on the laptop. Streams webcam frames to the Jetson and draws the detections it returns.

    .venv/bin/python cam_client.py                       # live window, q to quit
    .venv/bin/python cam_client.py --headless --frames 300   # no window, print timing stats
"""
import argparse
import json
import socket
import statistics
import time

import cv2

from common import COCO, recv_msg, send_msg


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default="192.168.55.1")
    ap.add_argument("--port", type=int, default=5600)
    ap.add_argument("--cam", type=int, default=0)
    ap.add_argument("--quality", type=int, default=80)
    ap.add_argument("--headless", action="store_true")
    ap.add_argument("--frames", type=int, default=0, help="stop after N frames (0 = run until q)")
    a = ap.parse_args()

    cap = cv2.VideoCapture(a.cam)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    sock = socket.create_connection((a.host, a.port))
    sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)

    rtts, infers, seen = [], [], {}
    t_start, n = time.perf_counter(), 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        jpg = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, a.quality])[1].tobytes()
        t0 = time.perf_counter()
        send_msg(sock, jpg)
        res = json.loads(recv_msg(sock))
        rtt = (time.perf_counter() - t0) * 1e3
        n += 1
        rtts.append(rtt)
        infers.append(res["ms"]["infer"])
        fps = n / (time.perf_counter() - t_start)

        for x1, y1, x2, y2, s, c in res["dets"]:
            seen[COCO[c]] = seen.get(COCO[c], 0) + 1
            if not a.headless:
                cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)), (0, 200, 0), 2)
                cv2.putText(frame, f"{COCO[c]} {s:.2f}", (int(x1), max(15, int(y1) - 5)),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 200, 0), 2)
        if not a.headless:
            m = res["ms"]
            cv2.putText(frame, f"{res['backend']}  {fps:.1f} fps  rtt {rtt:.0f} ms  infer {m['infer']:.1f} ms",
                        (8, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (0, 0, 255), 2)
            cv2.imshow("Jetson YOLOv8n", frame)
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break
        if a.frames and n >= a.frames:
            break

    def pct(v, p):
        return sorted(v)[min(len(v) - 1, int(p / 100 * len(v)))]

    if rtts:
        print(f"backend={res['backend']} frames={n} fps={fps:.1f}")
        print(f"round trip ms: mean {statistics.mean(rtts):.1f}  p50 {pct(rtts, 50):.1f}  p95 {pct(rtts, 95):.1f}")
        print(f"jetson infer ms: mean {statistics.mean(infers):.1f}  p50 {pct(infers, 50):.1f}  p95 {pct(infers, 95):.1f}")
        print("detections (frames):", dict(sorted(seen.items(), key=lambda kv: -kv[1])))
    cap.release()
    sock.close()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
