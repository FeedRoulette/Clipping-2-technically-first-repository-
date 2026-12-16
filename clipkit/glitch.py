"""glitch.py CLIP.mp4 [...] - finds 'in-between' frames: 1-2 frames that look unlike BOTH neighbours while the
frames around them match each other (a stray shot, a wrong crop, a bad blend). Center 1080x1080 region, 96x96 gray."""
import sys, subprocess, numpy as np
for f in sys.argv[1:]:
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=r_frame_rate", "-of", "csv=p=0", f],
                       capture_output=True, text=True).stdout.strip().split("/")
    fps = int(r[0]) / int(r[1])
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-vf", "crop=1080:1080:0:420,scale=96:96,format=gray", "-f", "rawvideo", "-"],
                         capture_output=True).stdout
    t = np.frombuffer(raw, np.uint8).reshape(-1, 96, 96).astype(np.int16)
    D = lambda i, j: float(np.abs(t[i] - t[j]).mean())
    hits = []
    for i in range(1, len(t) - 3):
        for w in (1, 2):                                   # w odd frames between i-1 and i+w
            if i + w >= len(t): continue
            out = D(i - 1, i + w); ins = min(D(i - 1, i + k) for k in range(w)), min(D(i + k, i + w) for k in range(w))
            if out < 8 and min(ins) > 18 and min(ins) > 3 * out:
                hits.append((round(i / fps, 2), w, round(out, 1), round(min(ins), 1)))
    print(f, "GLITCH" if hits else "clean", hits[:20])
