"""wordcut.py SRC words.aligned.json '[[first_word_start, last_word_start], ...]'
Pieces are given by the START TIMES of their first and last word (as printed from the aligned json).
Each edge is placed at the QUIETEST 5 ms point between the neighbouring words (never inside a word).
Prints the EDL plus the depth of every cut (dB below speech); anything above -18 dB is flagged GLUED."""
import json, subprocess, sys
import numpy as np

src, wf, pieces = sys.argv[1], sys.argv[2], json.loads(sys.argv[3])
W = json.load(open(wf))
W = W if isinstance(W, list) else W["words"]
lo = min(p[0] for p in pieces) - 3
hi = max(p[1] for p in pieces) + 6
pcm = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(lo), "-to", str(hi), "-i", src, "-ac", "1", "-ar", "16000",
                      "-f", "s16le", "-"], capture_output=True).stdout
a = np.frombuffer(pcm, np.int16).astype(float)
hop = 80
n = len(a) // hop
db = 20 * np.log10(np.sqrt((a[:n * hop].reshape(n, hop) ** 2).mean(1)) + 1)
db -= np.percentile(db, 95)


def idx(t):
    k = min(range(len(W)), key=lambda i: abs(W[i]["s"] - t))
    assert abs(W[k]["s"] - t) < 0.02, f"no word starts at {t}"
    return k


def quiet(t0, t1):
    i0, i1 = int((t0 - lo) * 200), max(int((t0 - lo) * 200) + 1, int((t1 - lo) * 200))
    seg = db[i0:i1]
    k = int(np.argmin(seg))
    return lo + (i0 + k) / 200, float(seg[k])


edl, rep = [], []
for f, l in pieces:
    i, j = idx(f), idx(l)
    ps = W[i - 1]["e"] if i > 0 else W[i]["s"] - 0.3
    st, d0 = quiet(max(ps - 0.02, W[i]["s"] - 0.14), W[i]["s"] + 0.03)   # tight: the aligner drops fillers, a wide window can swallow a "like"
    ne = W[j + 1]["s"] if j + 1 < len(W) else W[j]["e"] + 0.3
    en, d1 = quiet(W[j]["e"] - 0.03, min(ne + 0.02, W[j]["e"] + 0.14))
    edl.append([round(st, 3), round(en, 3)])
    rep.append(f"  {W[i]['w']}..{W[j]['w']}: in {d0:.0f}dB out {d1:.0f}dB" + ("  GLUED" if max(d0, d1) > -18 else ""))
print(json.dumps(edl))
print("\n".join(rep))
print("total %.1f s" % sum(b - a for a, b in edl))
