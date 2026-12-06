"""desilence.py SRC '[[a,b],...]' [max_gap=0.30] -- split EDL pieces wherever the AUDIO is silent for > max_gap.
Silence = 20 ms RMS more than 30 dB below the piece's speech level (95th pct). Keeps 0.08 s of air each side of a cut.
Prints the new EDL. Use after wordcut: word timings miss pauses that sit inside an aligned word's span."""
import sys, json, subprocess
import numpy as np
src, pieces = sys.argv[1], json.loads(sys.argv[2])
gap = float(sys.argv[3]) if len(sys.argv) > 3 else 0.30
out = []
for a, b in pieces:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a}", "-to", f"{b}", "-i", src, "-ac", "1", "-ar", "16000",
                          "-f", "s16le", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, np.int16).astype(float); h = 320
    e = np.array([20 * np.log10(np.sqrt(np.mean(x[i:i + h] ** 2)) + 1) for i in range(0, len(x) - h, h)])
    quiet = e < np.percentile(e, 95) - 30
    cur = a; i = 0; n = len(e)
    while i < n:
        if quiet[i]:
            j = i
            while j < n and quiet[j]: j += 1
            if (j - i) * 0.02 > gap and i > 0 and j < n:
                s0, s1 = a + i * 0.02 + 0.08, a + j * 0.02 - 0.08
                out.append([round(cur, 3), round(s0, 3)]); cur = s1
                print(f"  cut silence {a + i * 0.02:.2f}-{a + j * 0.02:.2f} ({(j - i) * 0.02:.2f}s)", file=sys.stderr)
            i = j
        else:
            i += 1
    out.append([round(cur, 3), b])
print(json.dumps(out)); print("total", round(sum(q - p for p, q in out), 2), file=sys.stderr)
