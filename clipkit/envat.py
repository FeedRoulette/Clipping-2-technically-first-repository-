"""envat.py SRC a b [a b ...] -- print 20 ms loudness (dB rel. to window max) to find clean cut points."""
import sys, subprocess
import numpy as np
src = sys.argv[1]; v = [float(x) for x in sys.argv[2:]]
for a, b in zip(v[::2], v[1::2]):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a}", "-to", f"{b}", "-i", src, "-ac", "1", "-ar", "16000",
                          "-f", "s16le", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, np.int16).astype(float); h = 320
    e = np.array([20 * np.log10(np.sqrt(np.mean(x[i:i + h] ** 2)) + 1) for i in range(0, len(x) - h, h)])
    print(f"-- {a}-{b}: " + " ".join(f"{a + i * 0.02:.2f}:{v - e.max():.0f}" for i, v in enumerate(e)))
