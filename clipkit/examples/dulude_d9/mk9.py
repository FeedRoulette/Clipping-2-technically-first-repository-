"""mk9.py NAME... -> d9/specs/NAME.json from d9/clips9.py (Guillaume Dulude, Pantelis episode, Dec 21).
Pieces = (first word start, last word start) in EPISODE seconds; words come from d9/w2/NAME.aligned.json (range tx)."""
import json, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from clips9 import C, D9, H
CK = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
MU = CK + "/assets/music/"
MID = {"court", "danger", "change", "bored", "couple", "exclude", "workshop", "hate", "self", "trust", "tribes", "psych", "goal", "build"}
def kw(ws): return sorted({w + p for w in ws for p in ["", ",", ".", "?", "!"]})
for name in sys.argv[1:]:
    c = C[name]
    W = json.load(open(f"{D9}/w2/{c.get('w', name)}.aligned.json")); W = W["words"] if isinstance(W, dict) else W
    edl = []
    for pc in c["pieces"]:
        a, b = pc[0], pc[1]; o = pc[2] if len(pc) > 2 else {}
        i = min(range(len(W)), key=lambda k: abs(W[k]["s"] - a)); j = min(range(len(W)), key=lambda k: abs(W[k]["s"] - b))
        s = W[i]["s"] - 0.03; e = W[j]["e"] + 0.06
        if i > 0: s = max(s, W[i - 1]["e"] + 0.01)
        if j + 1 < len(W): e = min(e, W[j + 1]["s"] - 0.01)
        if "emax" in o: e = min(e, o["emax"])        # stop before a host-only shot starts
        if "smin" in o: s = max(s, o["smin"])        # start after a host-only shot ends
        if "e" in o: e = o["e"]                      # hard end (aligner cut a word's tail short)
        if "s" in o: s = o["s"]                      # hard start (aligner squeezed a short word, e.g. "I", into the previous word)
        edl.append([round(s, 3), round(e, 3)])
    s = json.load(open(CK + "/examples/base_spec.json")); s.pop("_note", None)
    s.update({"name": name, "src": c.get("src", f"{D9}/ep.mp4"), "words": f"{D9}/w2/{c.get('w', name)}.aligned.json", "edl": edl,
              "music": MU + c["music"], "theme": {"accent": c["accent"]},
              "hook_lines": [[c["hook"][0], "white"], [c["hook"][1], "accent"]], "keywords": kw(c["kw"]),
              "broll": [], "emoji_pops": [{"at": t, "emoji": e} for t, e in c.get("emoji", [])], "fixes": [[(lambda w: w.get("s_ws", w["s"]))(min(W, key=lambda w: abs(w["s"] - t))), x] for t, x in c.get("fixes", [])],
              "out": f"{D9}/out/{name}.mp4", "fit": 0.8, "head_gap": 15, "chin_off": 110, "lock_dx": 0.05, "chin_lock": True,
              "emoji_dy": 820, "hook_focus": "right", "broll_snap": False, "focus_cap": 0.62, "split_fit": 0.8,
              "broll_min_t": 3.4, "lock_dfh": 0.15, "broll_hard": True,
              "bleep": [[w["s"] - 0.02, w["e"] + 0.02] for w in W if w["w"].lower().strip(",.?!").startswith("nigg")]})
    s["broll"] = [dict({"from": edl[i][0], "to": edl[j][1], "file": D9 + "/stock/" + f, "offset": off, "style": "full"},
                       **({"pad_out": 0.17} if len(b) < 5 else b[4])) for b in c.get("broll", []) for i, j, f, off in [b[:4]]]
    if "broll_min_t" in c:   # Dec 30: a b-roll that must cover an early host cutaway
        s["broll_min_t"] = c["broll_min_t"]
    s["segments"] = s["edl"]
    # host-only shots (from cuts.txt + frame sheets) that land in the EDL and are not under b-roll = listener cutaway -> FAIL
    cov = [(edl[b[0]][0], edl[b[1]][1]) for b in c.get("broll", [])]
    for h0, h1 in H.get(name, []):
        for a, b in edl:
            x0, x1 = max(a, h0), min(b, h1)
            if x1 > x0 and not any(c0 <= x0 and x1 <= c1 for c0, c1 in cov):
                print(f"  !! HOST SHOT {h0}-{h1} visible {x0:.2f}-{x1:.2f} in piece {a}-{b}")
    if name in MID:   # Dec 23: user "captions in the MIDDLE, stop zooming in" -> Lutnick layout: face size capped, captions under the chin mid-screen
        s.pop("fit", None); s.update({"max_face_h": 540, "min_fit": 0.45, "chin_off": 60, "split_fit": 0.52, "split_half": True})
    s.update(c.get("extra", {}))
    os.makedirs(f"{D9}/specs", exist_ok=True); os.makedirs(f"{D9}/edl", exist_ok=True); os.makedirs(f"{D9}/out", exist_ok=True)
    json.dump(edl, open(f"{D9}/edl/{name}.json", "w"))
    json.dump(s, open(f"{D9}/specs/{name}.json", "w"), indent=1)
    txt = " ".join(w["w"] for w in W if any(a - 0.01 <= w["s"] <= b + 0.01 for a, b in edl))
    print(name, len(edl), "pieces", f"{sum(b - a for a, b in edl) / 1.1:.1f}s ::", txt)
