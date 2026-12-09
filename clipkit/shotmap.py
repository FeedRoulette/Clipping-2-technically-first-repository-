"""shotmap.py SRC OUT.npy : 4 fps rows [t, cls, face_w_frac, face_cx_frac, robe_white]
cls: 2 = Gurudev close-up (big face, white robe below), 1 = other person close-up, 3 = wide/two-shot (small faces), 0 = no face"""
import sys, subprocess, numpy as np, cv2
src, out = sys.argv[1], sys.argv[2]
W, H = 480, 270
det = cv2.FaceDetectorYN.create('/tmp/claude-0/v2/code/yunet.onnx', '', (W, H), 0.6, 0.3, 50)
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', src, '-vf', f'fps=4,scale={W}:{H}', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
rows = []; i = 0
while True:
    b = p.stdout.read(W * H * 3)
    if len(b) < W * H * 3: break
    f = np.frombuffer(b, np.uint8).reshape(H, W, 3)
    _, fs = det.detect(f)
    t = i / 4.0; i += 1
    if fs is None or len(fs) == 0:
        rows.append([t, 0, 0, 0, 0]); continue
    fs = sorted(fs, key=lambda r: -r[2])
    x, y, w, h = [float(v) for v in fs[0][:4]]
    # robe: region below the face
    y0, y1 = int(min(H - 1, y + h * 1.3)), int(min(H, y + h * 3.0))
    x0, x1 = int(max(0, x - w * 0.3)), int(min(W, x + w * 1.3))
    reg = f[y0:y1, x0:x1]
    wh = 0.0
    if reg.size:
        hsv = cv2.cvtColor(reg, cv2.COLOR_BGR2HSV)
        wh = float(((hsv[..., 2] > 170) & (hsv[..., 1] < 60)).mean())
    big = w / W > 0.09
    cls = (2 if wh > 0.35 else 1) if big else 3
    rows.append([t, cls, w / W, (x + w / 2) / W, wh])
np.save(out, np.array(rows, np.float32))
print('done', out, len(rows))
