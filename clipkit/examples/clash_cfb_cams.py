"""per-facecam motion (mouth/head) at 10 fps during the tier-board layout -> who is talking / reacting"""
import cv2, numpy as np, sys
SRC = "/home/user/work8/src/cfb.mp4"
CAMS = {"joel": (0, 0, 348, 530), "bengal": (0, 540, 348, 1080), "desmond": (1572, 0, 1920, 530), "hayes": (1572, 540, 1920, 1080)}
def motion(t0, t1, fps=10):
    cap = cv2.VideoCapture(SRC); cap.set(cv2.CAP_PROP_POS_MSEC, t0 * 1000)
    out, prev, ts = [], None, []
    step = cap.get(5) / fps; k = 0; nxt = 0
    while True:
        t = cap.get(cv2.CAP_PROP_POS_MSEC) / 1000
        ok, f = cap.read()
        if not ok or t > t1: break
        if k >= nxt:
            nxt += step
            g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32)
            regs = [cv2.resize(g[y0 + 120:y0 + 420, x0 + 50:x1 - 50], (60, 60)) for x0, y0, x1, y1 in CAMS.values()]
            if prev is not None:
                out.append([float(np.abs(r - p).mean()) for r, p in zip(regs, prev)]); ts.append(t)
            prev = regs
        k += 1
    return np.array(ts), np.array(out)
if __name__ == "__main__":
    ts, m = motion(float(sys.argv[1]), float(sys.argv[2]))
    names = list(CAMS)
    for i in range(0, len(ts), 5):
        w = m[i:i + 5].mean(0)
        print(f"{ts[i]:8.1f} " + " ".join(f"{n[:3]}:{v:5.1f}" for n, v in zip(names, w)) + "  -> " + names[int(np.argmax(w))])
