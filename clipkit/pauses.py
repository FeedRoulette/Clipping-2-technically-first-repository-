"""List every REAL SILENCE in a stretch of the source, with the words around it, so clip edges can be chosen by meaning.
usage: python3 -I pauses.py SPEC.json START END [MIN_MS]
Silence = the Demucs voice stem stays >= 8 dB under the local voice floor for >= MIN_MS (default 60) - the speaker is
really not making a sound there (micro-pauses between fast words count). Cutting at the centre can't clip a word."""
import json, sys
from pathlib import Path
import numpy as np

spec = json.load(open(sys.argv[1]))
A, B = float(sys.argv[2]), float(sys.argv[3])
MIN = (float(sys.argv[4]) if len(sys.argv) > 4 else 60) / 1000
W = sorted(json.load(open(spec["words"])), key=lambda w: w["s"])
venv = np.load(Path(spec["src"]).with_suffix(".vocal_env.npy"))


def floor_at(t):
    w = venv[max(0, int((t - 4) * 100)):int((t + 4) * 100)]
    w = w[~np.isnan(w)]
    return float(np.percentile(w, 10) + 0.35 * (np.percentile(w, 95) - np.percentile(w, 10))) if len(w) else -60.0


i, i1 = int(A * 100), min(int(B * 100), len(venv) - 1)
while i < i1:
    if not np.isnan(venv[i]) and venv[i] < floor_at(i / 100) - 8:
        j = i
        while j < i1 and not np.isnan(venv[j]) and venv[j] < floor_at(j / 100) - 8:
            j += 1
        if (j - i) / 100 >= MIN:
            c = (i + j) / 200
            before = [w["w"] for w in W if w.get("s_ws", w["s"]) < c][-5:]
            after = [w["w"] for w in W if w.get("s_ws", w["s"]) >= c][:5]
            print(f"  {c:8.2f}  silence {(j - i) * 10:4d} ms   ...{' '.join(before)} | {' '.join(after)}...")
        i = j
    else:
        i += 1
