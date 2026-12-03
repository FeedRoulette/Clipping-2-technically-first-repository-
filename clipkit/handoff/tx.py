import json, subprocess, sys, wave, numpy as np, os
from faster_whisper import WhisperModel
SRC = os.environ.get("CLIP_SRC", "/tmp/claude-0/drive_dl/stephen_garcia.mp4")
VOCAB = os.environ.get("CLIP_VOCAB") or ("Stephen Garcia, Coach Spurrier, Steve Spurrier, Coach Reeves, David Reeves, South Carolina, Gamecocks, "
         "Columbia, study hall, professor's car, polygraph, Auburn, East Carolina, NFL, Eric Hyman, accountability, non-negotiable.")
m = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8", cpu_threads=os.cpu_count())
for name, a, b in [(n, float(x), float(y)) for n, x, y in [sys.argv[1:4]]]:
    wav = f"/tmp/claude-0/v2/{name}.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(a), "-to", str(b), "-i", SRC, "-ac", "1", "-ar", "16000", wav], check=True)
    with wave.open(wav) as w:
        audio = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
    segs, _ = m.transcribe(audio, language="en", word_timestamps=True, initial_prompt=VOCAB, beam_size=5,
                           condition_on_previous_text=False, vad_filter=False)
    words = [{"w": x.word.strip(), "s": round(a + x.start, 3), "e": round(a + x.end, 3), "p": round(x.probability, 2)}
             for s in segs for x in s.words if x.word.strip()]
    json.dump(words, open(f"/tmp/claude-0/v2/{name}.words.json", "w"), indent=0)
    print(name, len(words), flush=True)
