"""Prove no word is clipped: transcribe EACH piece of a spec's edit on its own (exactly the audio that will be used)
and compare its first/last words with the intended words.  usage: python3 -I edgecheck.py SPEC.json [SPEC2.json ...]
Prints OK or CLIPPED per edge. Run after smart_edges.py, before rendering."""
import json, re, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel

m = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8", cpu_threads=4)
N = lambda s: [x for x in re.sub(r"[^a-z0-9' ]", " ", s.lower().replace("-", " ")).split() if x]
bad_total = 0
for sp in sys.argv[1:]:
    spec = json.load(open(sp))
    words = json.load(open(spec["words"]))
    print(f"== {spec['name']}")
    for seg in spec["segments"]:
        a, b = seg[0], seg[1]
        want = N(" ".join(w["w"] for w in words if a <= (w["s"] + w["e"]) / 2 < b))
        want_ws = N(" ".join(w["w"] for w in words if a <= w.get("s_ws", w["s"]) < b))   # Whisper's own timing: catches DROPPED words
        if want_ws and want_ws != want:
            print(f"  [{a:.2f},{b:.2f}] NOTE aligner vs whisper differ at edges: aligner '{' '.join(want[:2])}..{' '.join(want[-2:])}' whisper '{' '.join(want_ws[:2])}..{' '.join(want_ws[-2:])}'")
        if not want:
            print(f"  [{a:.2f},{b:.2f}] (no speech)"); continue
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", spec["src"], "-ac", "1",
                              "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
        x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
        x = np.concatenate([np.zeros(8000, np.float32), x, np.zeros(8000, np.float32)])   # silence pad: edges heard cleanly
        segs, _ = m.transcribe(x, language="en", beam_size=5, condition_on_previous_text=False, vad_filter=False,
                               initial_prompt="Umm, so, uh, I- I mean, like, you know, wait, no, no, okay.")
        got = N(" ".join(s.text for s in segs))
        okf = bool(got) and want[0] in got[:3]
        okl = bool(got) and want[-1] in got[-3:]
        flag = "OK" if okf and okl else "CHECK"
        bad_total += flag != "OK"
        print(f"  [{a:.2f},{b:.2f}] {flag}  want: {' '.join(want[:3])} ... {' '.join(want[-3:])}  |  heard: {' '.join(got[:3])} ... {' '.join(got[-3:])}")
print(f"edges to check: {bad_total}")
