"""Runs on the Jetson. Receives JPEG frames over TCP, runs YOLOv8n, returns detections + timings.

    python3 infer_server.py --backend ort         # ONNX Runtime on CPU (yolov8n.onnx)
    python3 infer_server.py --backend trt --engine yolov8n_fp16.engine   # TensorRT on GPU
"""
import argparse
import socket
import time

import cv2
import numpy as np

from common import letterbox, postprocess, recv_msg, send_json


class CvBackend:
    name = "opencv-cpu"

    def __init__(self, onnx):
        self.net = cv2.dnn.readNetFromONNX(onnx)

    def __call__(self, blob):
        self.net.setInput(blob)
        return self.net.forward()


class OrtBackend:
    """ONNX Runtime on the CPU (the Jetson's OpenCV 4.6 cannot run YOLOv8 ONNX graphs)."""
    name = "onnxruntime-cpu"

    def __init__(self, onnx):
        import onnxruntime as ort
        self.sess = ort.InferenceSession(onnx, providers=["CPUExecutionProvider"])
        self.inp = self.sess.get_inputs()[0].name

    def __call__(self, blob):
        return self.sess.run(None, {self.inp: blob})[0]


class TrtBackend:
    name = "tensorrt-gpu"

    def __init__(self, engine_path):
        import tensorrt as trt
        try:
            from cuda.bindings import runtime as cudart  # cuda-python >= 12.6
        except ImportError:
            from cuda import cudart
        self.cudart = cudart
        logger = trt.Logger(trt.Logger.WARNING)
        with open(engine_path, "rb") as f:
            self.engine = trt.Runtime(logger).deserialize_cuda_engine(f.read())
        self.ctx = self.engine.create_execution_context()
        _, self.stream = cudart.cudaStreamCreate()
        self.bufs = {}
        for i in range(self.engine.num_io_tensors):
            name = self.engine.get_tensor_name(i)
            shape = tuple(self.engine.get_tensor_shape(name))
            dtype = trt.nptype(self.engine.get_tensor_dtype(name))
            host = np.empty(shape, dtype)
            _, dev = cudart.cudaMalloc(host.nbytes)
            self.ctx.set_tensor_address(name, dev)
            is_in = self.engine.get_tensor_mode(name) == trt.TensorIOMode.INPUT
            self.bufs[name] = (host, dev, is_in)
        self.inp = next(n for n, b in self.bufs.items() if b[2])
        self.out = next(n for n, b in self.bufs.items() if not b[2])

    def __call__(self, blob):
        c = self.cudart
        h2d, d2h = c.cudaMemcpyKind.cudaMemcpyHostToDevice, c.cudaMemcpyKind.cudaMemcpyDeviceToHost
        host_in, dev_in, _ = self.bufs[self.inp]
        np.copyto(host_in, blob.astype(host_in.dtype))
        c.cudaMemcpyAsync(dev_in, host_in.ctypes.data, host_in.nbytes, h2d, self.stream)
        self.ctx.execute_async_v3(self.stream)
        host_out, dev_out, _ = self.bufs[self.out]
        c.cudaMemcpyAsync(host_out.ctypes.data, dev_out, host_out.nbytes, d2h, self.stream)
        c.cudaStreamSynchronize(self.stream)
        return host_out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--backend", choices=["cv", "ort", "trt"], default="trt")
    ap.add_argument("--onnx", default="yolov8n.onnx")
    ap.add_argument("--engine", default="yolov8n.engine")
    ap.add_argument("--port", type=int, default=5600)
    ap.add_argument("--conf", type=float, default=0.35)
    a = ap.parse_args()

    be = {"trt": lambda: TrtBackend(a.engine), "ort": lambda: OrtBackend(a.onnx),
          "cv": lambda: CvBackend(a.onnx)}[a.backend]()
    be(np.zeros((1, 3, 640, 640), np.float32))  # warm-up
    print(f"backend={be.name} listening on :{a.port}", flush=True)

    srv = socket.socket()
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind(("0.0.0.0", a.port))
    srv.listen(1)
    while True:
        conn, addr = srv.accept()
        conn.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        print("client", addr, flush=True)
        n = 0
        try:
            while True:
                jpg = recv_msg(conn)
                t0 = time.perf_counter()
                img = cv2.imdecode(np.frombuffer(jpg, np.uint8), cv2.IMREAD_COLOR)
                t1 = time.perf_counter()
                blob, r, px, py = letterbox(img)
                t2 = time.perf_counter()
                out = be(blob)
                t3 = time.perf_counter()
                dets = postprocess(out, r, px, py, a.conf)
                t4 = time.perf_counter()
                send_json(conn, {"dets": dets, "backend": be.name,
                                 "ms": {"decode": (t1 - t0) * 1e3, "pre": (t2 - t1) * 1e3,
                                        "infer": (t3 - t2) * 1e3, "post": (t4 - t3) * 1e3}})
                n += 1
        except (ConnectionError, OSError):
            print(f"client gone after {n} frames", flush=True)
        finally:
            conn.close()


if __name__ == "__main__":
    main()
