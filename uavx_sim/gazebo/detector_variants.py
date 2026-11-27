"""Try ArUco detector settings on saved Gazebo frames (dev tool)."""
import glob
import sys
import cv2

D = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50)


def det(img, up=1.0, per=0.02, sharpen=False, clahe=False, win=(3, 33, 6)):
    g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    if clahe:
        g = cv2.createCLAHE(2.0, (8, 8)).apply(g)
    if up != 1.0:
        g = cv2.resize(g, None, fx=up, fy=up, interpolation=cv2.INTER_CUBIC)
    if sharpen:
        g = cv2.addWeighted(g, 1.6, cv2.GaussianBlur(g, (0, 0), 1.2), -0.6, 0)
    p = cv2.aruco.DetectorParameters()
    p.minMarkerPerimeterRate = per
    p.adaptiveThreshWinSizeMin, p.adaptiveThreshWinSizeMax, p.adaptiveThreshWinSizeStep = win
    p.cornerRefinementMethod = cv2.aruco.CORNER_REFINE_SUBPIX
    c, i, rej = cv2.aruco.ArucoDetector(D, p).detectMarkers(g)
    return sorted(i.ravel().tolist()) if i is not None else []


VARIANTS = [("base", dict()), ("up2", dict(up=2, per=0.01, win=(3, 53, 4))),
            ("up2S", dict(up=2, per=0.01, sharpen=True, win=(3, 53, 4))),
            ("up3", dict(up=3, per=0.005, win=(3, 73, 4))),
            ("up3S", dict(up=3, per=0.005, sharpen=True, win=(3, 73, 4))),
            ("up2C", dict(up=2, per=0.01, clahe=True, win=(3, 53, 4)))]
for f in sorted(glob.glob(sys.argv[1] + "/*.png")):
    img = cv2.imread(f)
    print(f.split("/")[-1], " ".join(f"{n}:{det(img, **kw)}" for n, kw in VARIANTS))
