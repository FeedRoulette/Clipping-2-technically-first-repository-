"""txl.py CLIP: large-v3-turbo word transcript of a rendered clip (catches fillers / clipped onsets the small model misses)."""
import sys, subprocess, numpy as np
from faster_whisper import WhisperModel
a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", sys.argv[1], "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout, np.int16).astype(np.float32) / 32768
m = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8")
s, _ = m.transcribe(a, language="en", word_timestamps=True, condition_on_previous_text=False, beam_size=5)
print("TXL:", " ".join(f"{w.start:.1f}:{w.word.strip()}" for x in s for w in x.words))
