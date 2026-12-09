"""Rank SFX candidates against a reference transition hit averaged over several occurrences (content under each differs,
so averaging keeps what they share = the SFX). usage: sfxmatch2.py REF.wav "t1,t2,t3" CAND_DIR [maxlen]"""
import sys, glob, subprocess, numpy as np
import os
SR = 48000; H = int(0.01 * SR); NF = int(os.environ.get("NF", 25))
edges = np.geomspace(300, 20000, 25)
def load(p, ss=None, t=None):
    a = ["ffmpeg", "-v", "error"] + (["-ss", str(ss)] if ss is not None else []) + ["-i", p] + (["-t", str(t)] if t else []) + ["-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(a, capture_output=True).stdout, np.float32).astype(np.float64)
def onset(x, rel=0.15):
    h = int(0.001 * SR); e = np.array([np.sqrt(np.mean(x[i:i + h] ** 2)) for i in range(0, len(x) - h, h)])
    return max(0, int(np.argmax(e > rel * e.max())) * h - int(0.001 * SR))
def spec(x):
    F = []
    for k in range(NF):
        s = x[k * H:k * H + 2 * H]
        if len(s) < 2 * H: s = np.pad(s, (0, 2 * H - len(s)))
        S = np.abs(np.fft.rfft(s * np.hanning(len(s)))) ** 2; f = np.fft.rfftfreq(len(s), 1 / SR)
        F.append([10 * np.log10(S[(f >= a) & (f < b)].mean() + 1e-12) for a, b in zip(edges[:-1], edges[1:])])
    return np.array(F)
ref = sys.argv[1]; ts = [float(t) for t in sys.argv[2].split(",")]
R = []
for t in ts:
    x = load(ref, t - 0.05, 0.5); o = onset(x[:int(0.15 * SR)] if len(x) > 0 else x); R.append(spec(x[o:]))
R = np.mean(R, 0); R -= R.max()
maxlen = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
res = []
for p in glob.glob(sys.argv[3] + "/*.mp3"):
    x = load(p, None, 3)
    if len(x) < 0.03 * SR: continue
    y = x[onset(x):]
    e = np.array([20 * np.log10(np.sqrt(np.mean(y[i:i + H] ** 2)) + 1e-9) for i in range(0, len(y) - H, H)])
    ln = (np.nonzero(e > e.max() - 30)[0].max() + 1) * 0.01 if len(e) else 0
    if ln > maxlen: continue
    C = spec(y); C -= C.max(); C = np.maximum(C, -60); Rm = np.maximum(R, -60)
    w = np.linspace(0.6, 1.4, R.shape[1])                 # weigh highs (the speech under the reference lives low)
    d = np.mean(np.abs(C - Rm) * w)
    res.append((d, p.split("/")[-1], round(ln, 2)))
for d, n, ln in sorted(res)[:int(os.environ.get("TOP", 12))]: print(f"{d:.2f}  {n}  len {ln}s")
