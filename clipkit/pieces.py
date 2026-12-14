"""pieces.py SRC EDL.json [--write]  -- merge overlapping/abutting pieces, then transcribe EVERY piece on its own
with a disfluent prompt (low-confidence words in ?..?), so clipped first/last words, stutters and fillers show.
--write saves the merged EDL back."""
import json, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel
src, p = sys.argv[1], sys.argv[2]
E = json.load(open(p))
M = []
for a, b in E:
    if M and M[-1][0] <= a < M[-1][1] + 0.02: M[-1][1] = max(M[-1][1], b); print(f"# merged into piece {len(M)-1}")
    else: M.append([a, b])
if "--write" in sys.argv: json.dump(M, open(p, "w"))
m = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8")
def audio(a, b):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", src, "-ac", "1", "-ar", "16000",
                          "-f", "s16le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768
for i, (a, b) in enumerate(M):
    segs, _ = m.transcribe(audio(a, b), language="en", word_timestamps=True, beam_size=5, condition_on_previous_text=False,
                           initial_prompt="Umm, so, uh, I- I don't, like, it's, it's not a- hmm.")
    T = "--times" in sys.argv
    print(f"{i:2d} [{a:.2f},{b:.2f}]", " ".join((w.word.strip() if w.probability >= 0.6 else f"?{w.word.strip()}?")
                                             + (f"@{a + w.start:.2f}-{a + w.end:.2f}" if T else "") for s in segs for w in s.words), flush=True)
