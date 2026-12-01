"""Hard-cut detector: a cut is audible (chopped word / click) when the audio AT the cut frame is still loud.
Prints every cut whose edge level is within 15 dB of the clip's loud speech level.
usage: python3 -I cutcheck.py spec.json [edl.json]"""
import json, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import make as M, edl2
spec = json.load(open(sys.argv[1]))
M.SRC = spec["src"]
env = M._energy()
words = json.load(open(spec["words"]))
if len(sys.argv) > 2:
    edl = json.load(open(sys.argv[2]))
else:
    edl, _ = edl2.build3(words, spec["segments"], 24, spec.get("drop_at", []), pause=float(spec.get("pause", 0.5)),
                         env=env, log=lambda x: None)
seg = np.concatenate([env[int(a * 100):int(b * 100)] for a, b in edl])
loud = np.percentile(seg, 90)
bad = []
def near(x):
    return " ".join(w["w"] for w in words if abs((w["s"] + w["e"]) / 2 - x) < 0.35)
for k, (a, b) in enumerate(edl):
    for kind, x in (("start", a), ("end", b)):
        if kind == "start" and k > 0 and abs(edl[k - 1][1] - a) < 0.005: continue
        if kind == "end" and k + 1 < len(edl) and abs(edl[k + 1][0] - b) < 0.005: continue
        lvl = float(env[int(x * 100) - 1:int(x * 100) + 2].max() - loud)
        if lvl > -15:
            bad.append(f"{kind}@{x:.2f}({lvl:+.0f}dB:'{near(x)}')")
print(os.path.basename(spec["out"]), "HARD CUTS:", ", ".join(bad) if bad else "none")
