"""heads.py SRC EDL.json : flag piece edges that sit INSIDE sound (a stray syllable of the next/previous word).
For each end: loudness in the last 60 ms vs the quietest 30 ms within 0.25 s before it; for each start: first 60 ms vs 0.25 s after.
Flags ends/starts that are loud (> floor+25 dB) right at the edge."""
import json, subprocess, sys, numpy as np
src, E = sys.argv[1], json.load(open(sys.argv[2]))
def env(a, b):
    raw = subprocess.run(["ffmpeg","-v","error","-ss",f"{a:.3f}","-to",f"{b:.3f}","-i",src,"-ac","1","-ar","16000","-f","s16le","-"],capture_output=True).stdout
    x = np.frombuffer(raw, np.int16).astype(np.float32); n = 480
    return np.array([20*np.log10(np.sqrt((x[i:i+n]**2).mean())+1) for i in range(0, len(x)-n, n)])
for k, (a, b) in enumerate(E):
    e = env(b - 0.3, b + 0.01); edge, low = e[-2:].max(), e[:-2].min()
    msg = "LOUD END (check: next word leaking?)" if edge > low + 25 and edge > 50 else ""
    s = env(a - 0.01, a + 0.3); edge2, low2 = s[:2].max(), s[2:].min()
    msg2 = "LOUD START" if edge2 > 50 and s[:2].min() > 50 else ""
    print(f"{k} [{a},{b}] end {edge:.0f}dB (min before {low:.0f}) {msg} | start {edge2:.0f}dB {msg2}")
