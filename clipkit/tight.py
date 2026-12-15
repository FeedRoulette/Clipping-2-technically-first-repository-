"""tight.py SRC '[[a,b],...]' [--gap 0.4] [--pad 0.1] [--keep]
Sentence-level ranges -> final EDL with edges ONLY in real silence and every internal pause > gap removed.
Envelope: 10 ms RMS (dB). Local floor = 10th percentile over the range +-1.5 s; quiet = floor + 7 dB.
 - start edge: walk BACK from a to the first >= 70 ms quiet run; edge = run end - pad (never into the previous word).
 - end edge  : walk FORWARD from b to the first >= 70 ms quiet run; edge = run start + pad.
 - internal pauses: quiet runs > gap inside the range are cut down to pad on each side.
Prints the EDL json and flags edges with no silence nearby (continuous speech -> pick another boundary)."""
import json, subprocess, sys
import numpy as np

SRC = sys.argv[1]; R = json.loads(sys.argv[2])
GAP = float(sys.argv[sys.argv.index("--gap") + 1]) if "--gap" in sys.argv else 0.4
PAD = float(sys.argv[sys.argv.index("--pad") + 1]) if "--pad" in sys.argv else 0.1
HOP = 0.01
KEEP = "--keep" in sys.argv

def env(a, b):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(0, a):.3f}", "-to", f"{b:.3f}", "-i", SRC, "-ac", "1",
                          "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, np.int16).astype(np.float32)
    return np.array([20 * np.log10(np.sqrt((x[i:i + 160] ** 2).mean()) + 1) for i in range(0, len(x) - 160, 160)])

out, flags = [], []
for a, b in R:
    base = max(0, a - 1.5); e = env(base, b + 1.5); fl = np.percentile(e, 10); q = e <= fl + 7
    T = lambda i: base + i * HOP; I = lambda t: int(round((t - base) / HOP))
    # start: walk back from a
    i = I(a); run = 0; s_edge = None
    for j in range(i, max(0, i - 80), -1):
        run = run + 1 if q[j] else 0
        if run >= 7: s_edge = T(j + run) - PAD; break
    if s_edge is None: flags.append(f"START {a}: no silence within 0.8 s"); s_edge = a
    i = I(b); run = 0; e_edge = None
    for j in range(i, min(len(q), i + 80)):
        run = run + 1 if q[j] else 0
        if run >= 7: e_edge = T(j - run + 1) + PAD; break
    if e_edge is None: flags.append(f"END {b}: no silence within 0.8 s"); e_edge = b
    if KEEP: s_edge, e_edge = a, b          # --keep: hand-checked edges, only split internal pauses
    # internal pauses
    pieces, cur0 = [], s_edge
    i0, i1 = I(s_edge + PAD + 0.02), I(e_edge - PAD - 0.02)
    j = i0
    while j < i1:
        if q[j]:
            k = j
            while k < i1 and q[k]: k += 1
            if (k - j) * HOP > GAP:
                pieces.append([cur0, T(j) + PAD]); cur0 = T(k) - PAD
            j = k
        else:
            j += 1
    pieces.append([cur0, e_edge])
    out += [[round(x, 3), round(y, 3)] for x, y in pieces if y - x > 0.15]
print(json.dumps(out))
tot = sum(y - x for x, y in out)
print(f"# {len(out)} pieces, {tot:.1f} s source, {tot/1.1:.1f} s at 1.1", file=sys.stderr)
for f in flags: print("# FLAG", f, file=sys.stderr)
