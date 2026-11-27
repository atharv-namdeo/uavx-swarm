"""Shared bits: wire protocol, COCO names, YOLOv8 pre/post-processing."""
import json
import struct

import cv2
import numpy as np

COCO = ("person bicycle car motorcycle airplane bus train truck boat traffic_light fire_hydrant "
        "stop_sign parking_meter bench bird cat dog horse sheep cow elephant bear zebra giraffe "
        "backpack umbrella handbag tie suitcase frisbee skis snowboard sports_ball kite baseball_bat "
        "baseball_glove skateboard surfboard tennis_racket bottle wine_glass cup fork knife spoon bowl "
        "banana apple sandwich orange broccoli carrot hot_dog pizza donut cake chair couch potted_plant "
        "bed dining_table toilet tv laptop mouse remote keyboard cell_phone microwave oven toaster sink "
        "refrigerator book clock vase scissors teddy_bear hair_drier toothbrush").split()


def send_msg(sock, payload: bytes):
    sock.sendall(struct.pack("!I", len(payload)) + payload)


def _recv_exact(sock, n):
    buf = bytearray()
    while len(buf) < n:
        chunk = sock.recv(n - len(buf))
        if not chunk:
            raise ConnectionError("peer closed")
        buf += chunk
    return bytes(buf)


def recv_msg(sock) -> bytes:
    (n,) = struct.unpack("!I", _recv_exact(sock, 4))
    return _recv_exact(sock, n)


def send_json(sock, obj):
    send_msg(sock, json.dumps(obj).encode())


def letterbox(img, size=640):
    """Resize keeping aspect ratio, pad to size x size. Returns NCHW float32 blob, scale, pad."""
    h, w = img.shape[:2]
    r = min(size / h, size / w)
    nw, nh = round(w * r), round(h * r)
    px, py = (size - nw) // 2, (size - nh) // 2
    canvas = np.full((size, size, 3), 114, np.uint8)
    canvas[py:py + nh, px:px + nw] = cv2.resize(img, (nw, nh), interpolation=cv2.INTER_LINEAR)
    blob = canvas[:, :, ::-1].transpose(2, 0, 1)[None].astype(np.float32) / 255.0
    return np.ascontiguousarray(blob), r, px, py


def postprocess(out, r, px, py, conf=0.35, iou=0.45):
    """YOLOv8 output (1, 84, N) -> list of [x1, y1, x2, y2, score, cls] in original-image pixels."""
    p = out.reshape(84, -1).T
    scores = p[:, 4:]
    cls = scores.argmax(1)
    sc = scores[np.arange(len(cls)), cls]
    keep = sc > conf
    if not keep.any():
        return []
    p, cls, sc = p[keep], cls[keep], sc[keep]
    cx, cy, bw, bh = p[:, 0], p[:, 1], p[:, 2], p[:, 3]
    x1 = (cx - bw / 2 - px) / r
    y1 = (cy - bh / 2 - py) / r
    boxes = np.stack([x1, y1, bw / r, bh / r], 1)
    # Per-class NMS that also works on OpenCV 4.6 (no NMSBoxesBatched): shift each class's
    # boxes far apart so boxes of different classes never overlap.
    shifted = boxes.copy()
    shifted[:, :2] += cls[:, None] * 4096.0
    idx = cv2.dnn.NMSBoxes(shifted.tolist(), sc.tolist(), conf, iou)
    dets = []
    for i in np.array(idx).flatten():
        x, y, w, h = boxes[i]
        dets.append([round(float(x), 1), round(float(y), 1), round(float(x + w), 1),
                     round(float(y + h), 1), round(float(sc[i]), 3), int(cls[i])])
    return dets
