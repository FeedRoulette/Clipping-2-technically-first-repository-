"""edgecheck.py OUT.mp4 ... : at every b-roll edge (from OUT.faces.json) there must be exactly ONE picture switch
within +-6 frames (diff > 30 on the picture band above the captions). Prints ok or the diff window."""
import cv2, numpy as np, json, sys
SP = 1.0
args = [a for a in sys.argv[1:] if not a.startswith('--speed=')]
for a in sys.argv[1:]:
    if a.startswith('--speed='): SP = float(a.split('=')[1])   # spec 'speed': b-roll windows are in pre-speed time
for f in args:
    W = [[a / SP, b / SP] for a, b in json.load(open(f + '.faces.json'))['broll_windows']]
    c = cv2.VideoCapture(f); fps = c.get(5); p = None; d = []
    while True:
        ok, x = c.read()
        if not ok: break
        g = cv2.cvtColor(cv2.resize(x[620:1150], (108, 53)), cv2.COLOR_BGR2GRAY).astype(float)
        d.append(np.abs(g - p).mean() if p is not None else 0); p = g
    d = np.array(d); bad = []
    for a, b in W:
        for e in (a, b):
            k = int(round(e * fps)); w = d[max(0, k - 6):k + 7]
            if sum(v > 30 for v in w) != 1: bad.append((round(e, 2), [round(v) for v in w]))
    print(f.split('/')[-1], 'ok' if not bad else bad)
