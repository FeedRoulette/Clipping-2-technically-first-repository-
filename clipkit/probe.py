"""Hear a cut before using it: transcribe exactly what a viewer hears right AFTER a start cut / right BEFORE an end cut.
usage: python3 -I probe.py SRC start:T [end:T ...]
A start cut at T plays [T, T+2.5]; an end cut at T plays [T-2.5, T]. Silence-padded like edgecheck. If the first / last
word comes back mangled ("fans" for "Sands", "loss" for "losses"), the cut clips it: pick another time."""
import re, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel

m = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8", cpu_threads=4)
src = sys.argv[1]
for arg in sys.argv[2:]:
    side, t = arg.split(":"); t = float(t)
    a, b = (t, t + 2.5) if side == "start" else (t - 2.5, t)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", src, "-ac", "1", "-ar", "16000",
                          "-f", "s16le", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    x = np.concatenate([np.zeros(8000, np.float32), x, np.zeros(8000, np.float32)])
    segs, _ = m.transcribe(x, language="en", beam_size=5, condition_on_previous_text=False, vad_filter=False,
                           initial_prompt="Umm, so, uh, I- I mean, like, you know, wait, no, no, okay.")
    txt = " ".join(s.text.strip() for s in segs)
    print(f"  {side:5s} {t:8.2f}: {'...' if side == 'end' else ''}{txt}{'...' if side == 'start' else ''}")
