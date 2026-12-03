"""jittercheck.py OUT.mp4 -- measures framing jitter in a finished clip.
Tracks the biggest face per frame (YuNet). Reports:
  - drift: face centre moving > 25 px between consecutive frames with NO picture cut (= sliding/zooming framing)
  - jumps: big face position changes at picture cuts (jump cuts; expected, but counted)
A clip passes when drift events == 0."""
import sys, subprocess, json
import numpy as np, cv2
from pathlib import Path

out = sys.argv[1]
W, H = 270, 480
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", out, "-vf", f"scale={W}:{H}", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
                     capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W, 3)
det = cv2.FaceDetectorYN.create(str(Path(__file__).parent / "yunet.onnx"), "", (W, H), 0.7)
fps = 24000 / 1001
prev, prev_c, drift, jumps = None, None, [], 0
for i, f in enumerate(fr):
    g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.int16)
    cut = prev is not None and np.abs(g - prev).mean() > 14
    prev = g
    _, faces = det.detect(f)
    c = None
    if faces is not None and len(faces):
        b = max(faces, key=lambda x: x[2] * x[3])
        c = (b[0] + b[2] / 2, b[1] + b[3] / 2, b[3])
    if c is not None and prev_c is not None:
        d = ((c[0] - prev_c[0]) ** 2 + (c[1] - prev_c[1]) ** 2) ** 0.5 * 4   # in 1080-wide px
        if cut:
            jumps += 1
        elif d > 25 and abs(c[2] - prev_c[2]) / max(c[2], prev_c[2]) < 0.4:   # same face, moved without a cut
            drift.append((round(i / fps, 2), round(d)))
    prev_c = c
print(f"{Path(out).name}: frames {len(fr)}  picture cuts with face {jumps}  DRIFT (face slides >25px w/o cut): {len(drift)} {drift[:12]}")
