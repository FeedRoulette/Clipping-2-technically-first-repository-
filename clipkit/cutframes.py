"""cutframes.py CLIP.mp4 OUT.png - every hard cut in a rendered clip as a strip of the 2 frames before and 3 after
(exact frames, no seeking), plus a sensitive stray-frame scan. Look at the sheet: the first frame after a cut must
already be the new shot's correct framing."""
import sys, subprocess, numpy as np
f, out = sys.argv[1], sys.argv[2]
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-vf", "crop=1080:1080:0:420,scale=96:96,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
t = np.frombuffer(raw, np.uint8).reshape(-1, 96, 96).astype(np.int16)
d = np.abs(np.diff(t, axis=0)).mean(axis=(1, 2))
cuts = [i + 1 for i in range(len(d)) if d[i] > 18]
stray = [i for i in range(1, len(t) - 3) for w in (1, 2, 3) if i + w < len(t)
         and min(float(np.abs(t[i - 1] - t[i + k]).mean()) for k in range(w)) > 12
         and float(np.abs(t[i - 1] - t[i + w]).mean()) < 0.5 * min(float(np.abs(t[i - 1] - t[i + k]).mean()) for k in range(w))]
print(f, "cuts at frames", cuts, "| stray-frame suspects", sorted(set(stray)))
sel = "+".join(f"between(n,{max(0, c - 2)},{c + 2})" for c in cuts[:24])
if sel:
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f, "-vf", f"select='{sel}',scale=120:-1,tile=5x{min(len(cuts), 24)}", "-vsync", "0", "-frames:v", "1", out])
