import cv2, json, sys, numpy as np
# classify each source frame inside the EDL as STEVE (matches ref frame histogram) or OTHER; print OTHER runs under kept pieces
src, edl, ref_t = sys.argv[1], json.load(open(sys.argv[2])), float(sys.argv[3])
cap = cv2.VideoCapture(src); fps = cap.get(cv2.CAP_PROP_FPS)
def hist(f):
    h = cv2.calcHist([cv2.cvtColor(cv2.resize(f, (160, 90)), cv2.COLOR_BGR2HSV)], [0, 1], None, [24, 16], [0, 180, 0, 256]); return cv2.normalize(h, h).flatten()
cap.set(cv2.CAP_PROP_POS_FRAMES, int(ref_t * fps)); ok, r = cap.read(); R = hist(r)
for a, b in edl:
    cap.set(cv2.CAP_PROP_POS_FRAMES, int(a * fps)); run = None; t = a
    while t < b:
        ok, f = cap.read(); t = cap.get(cv2.CAP_PROP_POS_FRAMES) / fps
        if not ok: break
        st = cv2.compareHist(R, hist(f), cv2.HISTCMP_CORREL) > 0.6
        if not st and run is None: run = t
        if st and run is not None: print(f"  OTHER {run:.2f}-{t:.2f} (piece {a}-{b})"); run = None
    if run is not None: print(f"  OTHER {run:.2f}-{b:.2f} (piece {a}-{b})")
