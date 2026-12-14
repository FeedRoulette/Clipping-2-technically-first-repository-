"""edges2.py EDL.json [keys..] -- edges ONLY in real silence (Dec 14 fix for cut word tails).
Aligner word ends are early (final consonants: percen-T, governmen-T, lik-E), so an edge at the word end clips it.
For every edge: 10 ms RMS envelope, local floor = 10th pct over +-1.5 s, quiet = floor + 7 dB.
 end  : from the last word's aligned end, walk FORWARD to the first run of >= 70 ms quiet; edge = run start + 50 ms.
 start: from the first word's aligned start, walk BACK to the first run of >= 70 ms quiet; edge = run end - 50 ms.
No quiet run within 0.7 s = continuous speech/crosstalk -> FLAG (choose another boundary).
Also reports pauses > 0.5 s inside each piece (cut them) and merges pieces that are contiguous in the source (gap <= 0.5 s)."""
import json, subprocess, sys
import numpy as np
SRC = "/tmp/claude-0/v2/mypip/src/pitch.mp4"
W = [w for w in json.load(open("/tmp/claude-0/v2/mypip/work/aligned.json")) if w["e"] > w["s"]]
HOP = 0.01

def env(a, b):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(0, a):.3f}", "-to", f"{b:.3f}", "-i", SRC, "-ac", "1",
                          "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, np.int16).astype(np.float32)
    n = 160
    return np.array([20 * np.log10(np.sqrt((x[i:i + n] ** 2).mean()) + 1) for i in range(0, len(x) - n, n)])

def quiet_mask(t0, t1):
    e = env(t0 - 1.5, t1 + 1.5)
    fl = np.percentile(e, 10)
    return e <= fl + 7, max(0, t0 - 1.5), e, fl

def find_end(t):            # t = aligned word end
    q, base, e, fl = quiet_mask(t, t + 0.8)
    i = int((t - 0.03 - base) / HOP)
    run = 0
    for j in range(max(0, i), min(len(q), i + 80)):
        run = run + 1 if q[j] else 0
        if run >= 7: return round(base + (j - run + 1) * HOP + 0.05, 3), True
    return round(t + 0.06, 3), False

def find_start(t):
    q, base, e, fl = quiet_mask(t - 0.8, t)
    i = int((t + 0.03 - base) / HOP)
    run = 0
    for j in range(min(len(q) - 1, i), max(-1, i - 80), -1):
        run = run + 1 if q[j] else 0
        if run >= 7: return round(base + (j + run) * HOP - 0.05, 3), True
    return round(t - 0.06, 3), False

def pauses(a, b):
    e = env(a, b); fl = np.percentile(env(a - 1, b + 1), 10)
    q = e <= fl + 7; out = []; run = 0
    for j, v in enumerate(q):
        run = run + 1 if v else 0
        if run == 51: out.append(round(a + (j - 50) * HOP, 2))
    return out

def fix(edl):
    out, rep = [], []
    for a, b in edl:
        first = min((w for w in W if w["s"] >= a - 0.06), key=lambda w: w["s"])
        last = max((w for w in W if w["s"] < b - 0.02), key=lambda w: w["s"])
        na, oka = find_start(first["s"]); nb, okb = find_end(max(last["e"], b - 0.05))
        if not oka: rep.append(f"FLAG start {a} ({first['w']}): no silence before it")
        if not okb: rep.append(f"FLAG end {b} ({last['w']}): no silence after it")
        out.append([na, nb])
    merged = [out[0]]
    for a, b in out[1:]:
        pa, pb = merged[-1]
        if 0 <= a - pb <= 0.5: merged[-1] = [pa, b]; rep.append(f"merged {pb}->{a}")
        else: merged.append([a, b])
    for a, b in merged:
        p = pauses(a, b)
        if p: rep.append(f"PAUSE >0.5s inside [{a},{b}] at {p}")
    return merged, rep

if __name__ == "__main__":
    E = json.load(open(sys.argv[1])); keys = sys.argv[2:] or list(E)
    for k in keys:
        e, rep = fix(E[k]); E[k] = e
        print("==", k, json.dumps(e)); [print("  ", r) for r in rep]
    json.dump(E, open(sys.argv[1].replace(".json", "_q.json"), "w"), indent=0)
