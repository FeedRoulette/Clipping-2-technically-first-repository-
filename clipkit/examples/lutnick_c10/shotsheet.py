"""shotsheet.py EP SHOTS.json A B OUT.jpg : one labelled thumb per shot overlapping [A,B]."""
import sys, cv2, json, numpy as np
ep, sj, A, B, out = sys.argv[1], sys.argv[2], float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
cap = cv2.VideoCapture(ep); th = []
for r in json.load(open(sj)):
    if r["b"] < A or r["a"] > B: continue
    cap.set(cv2.CAP_PROP_POS_MSEC, (r["a"] + r["b"]) / 2 * 1000); ok, fr = cap.read()
    fr = cv2.resize(fr, (320, 180)); cv2.rectangle(fr, (0, 0), (320, 24), (0, 0, 0), -1)
    cv2.putText(fr, f'{r["a"]:.2f}-{r["b"]:.2f}', (4, 18), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2); th.append(fr)
while len(th) % 5: th.append(np.zeros_like(th[0]))
cv2.imwrite(out, np.vstack([np.hstack(th[i:i + 5]) for i in range(0, len(th), 5)]))
