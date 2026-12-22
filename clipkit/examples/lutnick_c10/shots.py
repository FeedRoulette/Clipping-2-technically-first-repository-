"""shots.py EP CUTS OUT: classify each shot (between scene cuts) as W (both), H (Howard single), G (Gary single)."""
import sys, cv2, numpy as np, json
ep, cuts, out = sys.argv[1:4]
CK = "/home/user/Clipping-2-technically-first-repository-/clipkit"
det = cv2.FaceDetectorYN.create(CK + "/assets/models/face_detection_yunet_2023mar.onnx", "", (1280, 720), 0.6)
cap = cv2.VideoCapture(ep); dur = cap.get(cv2.CAP_PROP_FRAME_COUNT) / cap.get(cv2.CAP_PROP_FPS)
c = [0.0] + [float(x) for x in open(cuts)] + [dur]
res = []
for a, b in zip(c, c[1:]):
    labs = []
    for t in (a + (b - a) * 0.3, a + (b - a) * 0.7):
        cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000); ok, fr = cap.read()
        if not ok: continue
        _, f = det.detect(fr); f = [] if f is None else [x for x in f if x[2] > 60]
        desc = []
        for x in f:
            fx, fy, fw, fh = x[:4]
            roi = fr[max(0, int(fy - fh * 0.6)):int(fy), int(fx):int(fx + fw)]
            hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV) if roi.size else None
            green = float(((hsv[..., 0] > 45) & (hsv[..., 0] < 90) & (hsv[..., 1] > 80)).mean()) if roi.size else 0
            desc.append(("G" if green > 0.15 else "H", round(float(fx + fw / 2) / 1280, 2), int(fw)))
        labs.append(desc)
    res.append({"a": round(a, 2), "b": round(b, 2), "f": labs})
json.dump(res, open(out, "w"))
for r in res:
    k = set(); [k.update(d[0] for d in l) for l in r["f"]]
    lab = "W" if k == {"G", "H"} else ("".join(sorted(k)) or "?")
    print(f'{r["a"]:8.2f}-{r["b"]:8.2f} {lab:3} {r["f"]}')
