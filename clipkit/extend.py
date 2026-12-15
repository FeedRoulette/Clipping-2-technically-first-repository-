"""extend.py SRC EDL.json ... : sentence-end safety for every jump cut.
For each piece end, tails.py-style energy check proposes how far the word really rings on. Extend by
min(proposal, +0.15 s) (never into the next piece when it follows on in the source), then re-transcribe the piece:
if the extension adds a word (we grabbed the next word), back off to +0.06, then to the original end.
Writes the EDL in place and prints every change."""
import json, re, subprocess, sys, numpy as np
from faster_whisper import WhisperModel
src = sys.argv[1]; B = 0.03
m = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8")
def audio(a, b):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", src, "-ac", "1", "-ar", "16000",
                          "-f", "s16le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32)
def words(a, b):
    au = np.concatenate([audio(a, b) / 32768, np.zeros(8000, np.float32)])
    segs, _ = m.transcribe(au, language="en", beam_size=5, condition_on_previous_text=False,
                           initial_prompt="Umm, so, uh, I- I don't, like, it's, it's not a- hmm.")
    return [w for w in re.sub(r"[^a-z0-9' ]", " ", " ".join(s.text for s in segs).lower()).split()]
def proposal(b):
    w0 = b - 0.6; x = audio(w0, b + 0.6); n = int(16000 * B)
    p = np.array([20 * np.log10(np.sqrt((x[i:i + n] ** 2).mean()) + 1) for i in range(0, len(x) - n, n)])
    lo, hi = np.percentile(p, 10), np.percentile(p, 90); q = lo + 0.35 * (hi - lo); k = int(round((b - w0) / B))
    if p[max(0, k - 2):k].max() <= q: return b
    j = k
    while j < len(p) - 1 and not (p[j] <= q and p[j + 1] <= q): j += 1
    return w0 + j * B + 0.05
for ep in sys.argv[2:]:
    E = json.load(open(ep)); print("==", ep)
    for i, (a, b) in enumerate(E):
        nxt = E[i + 1][0] if i + 1 < len(E) and b <= E[i + 1][0] < b + 1.0 else None
        cap = b + 0.15 if nxt is None else min(b + 0.15, nxt - 0.02)
        pr = min(proposal(b), cap)
        if pr <= b + 0.01: continue
        base = words(a, b)
        for cand in (pr, b + 0.06):
            if cand <= b: continue
            w = words(a, cand)
            if len(w) <= len(base) + (1 if base and base[-1] not in w[-2:] else 0) and w[:len(base) - 1] == base[:len(base) - 1]:
                E[i][1] = round(cand, 3); print(f"  {i:2d} end {b:.2f}->{cand:.2f}  | {' '.join(w[-4:])}"); break
            print(f"  {i:2d} REJECT {b:.2f}->{cand:.2f}: '{' '.join(base[-3:])}' -> '{' '.join(w[-3:])}'")
    json.dump(E, open(ep, "w"))
