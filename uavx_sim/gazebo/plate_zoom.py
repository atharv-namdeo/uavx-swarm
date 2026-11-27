"""Two-stage small-marker test (dev): bright square plate -> crop -> upscale -> ArUco."""
import glob
import sys
import cv2
import numpy as np

D = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)


def plates(gray, min_px=8, max_px=120):
    t = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY | cv2.THRESH_OTSU)[1]
    t = cv2.threshold(gray, max(170, int(np.percentile(gray, 99.0))), 255, cv2.THRESH_BINARY)[1]
    n, lab, st, cen = cv2.connectedComponentsWithStats(t)
    out = []
    for k in range(1, n):
        x, y, w, h, a = st[k]
        if min_px <= w <= max_px and min_px <= h <= max_px and 0.6 < w / h < 1.6 and a > 0.3 * w * h:
            out.append((x, y, w, h))
    return out


def zoom_detect(img, scale=6, pad=0.6):
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    found = []
    p = cv2.aruco.DetectorParameters()
    p.cornerRefinementMethod = cv2.aruco.CORNER_REFINE_SUBPIX
    p.minMarkerPerimeterRate = 0.05
    det = cv2.aruco.ArucoDetector(D, p)
    for x, y, w, h in plates(g):
        m = int(max(w, h) * pad) + 2
        x0, y0 = max(0, x - m), max(0, y - m)
        crop = g[y0:y + h + m, x0:x + w + m]
        big = cv2.resize(crop, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
        c, i, _ = det.detectMarkers(big)
        if i is not None:
            for cc, ii in zip(c, i.ravel()):
                found.append((int(ii), cc.reshape(4, 2) / scale + (x0, y0)))
    return found


if __name__ == "__main__":
    for f in sorted(glob.glob(sys.argv[1] + "/*.png")):
        img = cv2.imread(f)
        g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        r = zoom_detect(img)
        print(f.split("/")[-1], "plates", len(plates(g)), "ids", [i for i, _ in r])
