"""earcheck.py SRC '[[a,b],...]'  -- "listen" to an EDL before rendering.
Builds the cut audio exactly as the edit will play it, transcribes it with a DISFLUENT prompt (so um / repeats / half
words are kept), and prints the words with a  ||  at every cut. Low-confidence words (p<0.5) are marked ?word? --
a clipped word at a cut usually shows up as a fragment or a ?low-confidence? word right next to ||."""
import sys, json, subprocess
import numpy as np
from faster_whisper import WhisperModel
src, edl = sys.argv[1], json.loads(sys.argv[2])
chunks = []
for a, b in edl:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a}", "-to", f"{b}", "-i", src, "-ac", "1", "-ar", "16000",
                          "-f", "s16le", "-"], capture_output=True).stdout
    chunks.append(np.frombuffer(raw, np.int16).astype(np.float32) / 32768)
cuts = np.cumsum([len(c) / 16000 for c in chunks])[:-1]
au = np.concatenate(chunks)
m = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8")
segs, _ = m.transcribe(au, language="en", word_timestamps=True, beam_size=5, condition_on_previous_text=False,
                       initial_prompt="Umm, so, uh, I- I don't, I don't know, like, you know, it's, it's not a- hmm.")
out, ci = [], 0
for s in segs:
    for w in s.words:
        while ci < len(cuts) and w.start >= cuts[ci] - 0.02:
            out.append("||"); ci += 1
        t = w.word.strip()
        out.append(t if w.probability >= 0.5 else f"?{t}?")
print(" ".join(out)); print("duration", round(len(au) / 16000, 2))
