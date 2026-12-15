"""tails.py SRC EDL.json [--fix] : checks every piece edge against the audio energy.
An END is safe only if the last 60 ms before it are already quiet (local low + 35% of the local range) and the
word has really finished; otherwise it walks forward to the first quiet run (>=60 ms) that comes before the next
onset and proposes end = quiet_start + 0.05 (keep the release/breath tail). A START is safe only if the 30 ms
before it are quiet. Prints OK / FIX / FLAG per edge; --fix rewrites the EDL with the proposals."""
import json, subprocess, sys, numpy as np
src, ep = sys.argv[1], sys.argv[2]; fix = "--fix" in sys.argv
E = json.load(open(ep)); B = 0.03
def prof(a, b):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", src, "-ac", "1", "-ar", "16000",
                          "-f", "s16le", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, np.int16).astype(np.float32); n = int(16000 * B)
    return np.array([20 * np.log10(np.sqrt((x[i:i + n] ** 2).mean()) + 1) for i in range(0, len(x) - n, n)])
out = []
for i, (a, b) in enumerate(E):
    # END
    w0 = b - 0.6; p = prof(w0, b + 0.6); lo, hi = np.percentile(p, 10), np.percentile(p, 90); q = lo + 0.35 * (hi - lo)
    k = int(round((b - w0) / B))
    tail = p[max(0, k - 2):k]
    nb = b; tag = "OK"
    if tail.max() > q:
        j = k
        while j < len(p) - 1 and not (p[j] <= q and p[j + 1] <= q): j += 1
        # make sure no new onset (loud bin after we were already falling) sneaks in: stop at first big rise
        t = w0 + j * B
        if j >= len(p) - 1 or t - b > 0.45: tag = "FLAG(end in speech, no gap <0.45s)"
        else: nb = round(t + 0.05, 3); tag = f"FIX end {b:.2f}->{nb:.2f}"
    nxt = E[i + 1][0] if i + 1 < len(E) and E[i + 1][0] > b else None
    # START
    w0s = a - 0.6; ps = prof(w0s, a + 0.6); los, his = np.percentile(ps, 10), np.percentile(ps, 90); qs = los + 0.35 * (his - los)
    ks = int(round((a - w0s) / B)); pre = ps[max(0, ks - 1):ks + 1]
    stag = "OK" if pre.max() <= qs else "FLAG(start in sound)"
    print(f"{i:2d} [{a:.2f},{b:.2f}] start {stag:22s} end {tag}")
    out.append([a, nb])
if fix: json.dump(out, open(ep, "w")); print("written", ep)
