import glob, sys, os, cv2
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from perception.small_marker import detect_small
for f in sorted(glob.glob(sys.argv[1] + "/*.png")):
    r = detect_small(cv2.imread(f))
    print(f.split("/")[-1], [(i, round(s, 1), e) for i, _, c, s, e in r])
