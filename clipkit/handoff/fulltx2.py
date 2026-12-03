"""Full-episode transcript for moment hunting. usage: python3 -I fulltx2.py SRC OUTDIR"""
import json, subprocess, sys, wave, os, numpy as np
from faster_whisper import WhisperModel
src, od = sys.argv[1], sys.argv[2]
os.makedirs(od, exist_ok=True)
wav = os.path.join(od, "full16k.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-ac", "1", "-ar", "16000", wav], check=True)
with wave.open(wav) as w:
    a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
m = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=os.cpu_count())
segs, _ = m.transcribe(a, language="en", vad_filter=True, condition_on_previous_text=False, beam_size=1)
lines = []
for s in segs:
    t = int(s.start)
    lines.append(f"[{t // 60}:{t % 60:02d} {s.start:.1f}-{s.end:.1f}] {s.text.strip()}")
open(os.path.join(od, "transcript.txt"), "w").write("\n".join(lines))
os.remove(wav)
print("done", src, len(lines), flush=True)
