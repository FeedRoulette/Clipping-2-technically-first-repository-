"""rl_wides.py NAME|edl.json ...  (Raw Law, run in the c4 work dir)
Lists the wide two-shots (cams.json face size < 0.15) each clip shows, in OUTPUT seconds, the way brief3 cuts them:
a camera cut within 0.5 s of a piece edge is HELD (the frame next to it fills the piece end), so that part of the
piece belongs to the neighbouring shot. Prints the force_x list (keys = output shot starts) and the host seconds."""
import json, sys
C = json.load(open('work/cams.json'))
def shot_at(t):
    for a, b, f in C:
        if a <= t < b: return (a, b, bool(f) and min(s for x, s in f) < 0.15)
    return (t, t, False)
for n in sys.argv[1:]:
    E = json.load(open(n if n.endswith('.json') else f'new/{n}.json'))
    if isinstance(E, dict): E = E['edl']
    c = 0; fx = []; tot = 0
    for a, b in E:
        segs = []; t = a
        while t < b - 1e-6:
            s0, s1, w = shot_at(t); e = min(b, s1)
            segs.append([t, e, w]); t = e if e > t else b
        if len(segs) > 1 and segs[1][0] - a < 0.5: segs[1][0] = a; segs.pop(0)      # held at the start
        if len(segs) > 1 and b - segs[-1][0] < 0.5: segs[-2][1] = b; segs.pop()     # held at the end
        for s, e, w in segs:
            if w and e - s > 0.05:
                o0, o1 = (c + s - a) / 1.1, (c + e - a) / 1.1; fx.append([round(o0, 2), -1]); tot += o1 - o0
                print(n, 'wide', round(s, 2), round(e, 2), '-> out', round(o0, 2), round(o1, 2))
        c += b - a
    print(n, 'FORCE', json.dumps(fx), 'host', round(tot, 1), 'dur', round(c / 1.1, 1))
