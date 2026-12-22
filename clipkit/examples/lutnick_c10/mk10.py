"""mk10.py NAME... -> c10/specs/NAME.json from clips10.py (Howard Lutnick brief, Dec 22).
Same piece/b-roll/fix mapping as dulude_d9/mk9.py, plus the brief's layout: white sentence-case hook boxes at the top,
captions lower-middle, a name line under the captions, calm music (587), no emoji, no stock, 30-90 s enforced."""
import json, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from clips10 import C, C10, G
CK = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
MU = CK + "/assets/music/"
SPEED = 1.1
def kw(ws): return sorted({w + p for w in ws for p in ["", ",", ".", "?", "!"]} | set(ws))
for name in sys.argv[1:]:
    c = C[name]
    W = json.load(open(f"{C10}/w2/{c.get('w', name)}.aligned.json")); W = W["words"] if isinstance(W, dict) else W
    edl = []
    for pc in c["pieces"]:
        a, b = pc[0], pc[1]; o = pc[2] if len(pc) > 2 else {}
        i = min(range(len(W)), key=lambda k: abs(W[k]["s"] - a)); j = min(range(len(W)), key=lambda k: abs(W[k]["s"] - b))
        assert abs(W[i]["s"] - a) < 0.05 and abs(W[j]["s"] - b) < 0.05, (name, pc, W[i], W[j])
        s = W[i]["s"] - 0.03; e = W[j]["e"] + 0.06
        if i > 0: s = max(s, W[i - 1]["e"] + 0.01)
        if j + 1 < len(W): e = min(e, W[j + 1]["s"] - 0.01)
        if "emax" in o: e = min(e, o["emax"])
        if "smin" in o: s = max(s, o["smin"])
        if "e" in o: e = o["e"]
        if "s" in o: s = o["s"]
        edl.append([round(s, 3), round(e, 3)])
    sw = lambda w: w.get("s_ws", w["s"])
    fixes = [[sw(min(W, key=lambda w: abs(w["s"] - t))), x] for t, x in c.get("fixes", [])]
    for k in range(1, len(W)):          # whisper splits "25 %" / "$350 ,000" into two tokens -> one caption word
        if W[k]["w"][:1] in "%," and W[k]["w"][1:2] in ("", "0", ".", ",") and not any(abs(f[0] - sw(W[k - 1])) < 1e-6 for f in fixes):
            fixes += [[sw(W[k - 1]), W[k - 1]["w"] + W[k]["w"]], [sw(W[k]), ""]]
    s = json.load(open(CK + "/examples/base_spec.json")); s.pop("_note", None)
    s.update({"name": name, "src": f"{C10}/dl/ep.mp4", "words": f"{C10}/w2/{c.get('w', name)}.aligned.json", "edl": edl,
              "music": MU + c.get("music", "587.mp3"), "theme": {"accent": c.get("accent", [255, 214, 0])},
              "hook_lines": [[h, "white"] for h in c["hook"]], "hook_max": c.get("hook_max", 50), "keywords": kw(c["kw"]),
              "logo": {"file": f"{C10}/nameline.png", "width": 720, "cy": 1640}, "music_start": 30.0,
              "broll": [], "emoji_pops": [], "fixes": fixes, "speed": c.get("speed", SPEED), "max_len": 95, "min_len": 30,
              "out": f"{C10}/out/{name}.mp4", "fit": 1.0, "fill": True, "bottom_fade": 220, "head_gap": 15, "chin_off": 190, "hook_top": 150, "lock_dx": 0.05, "chin_lock": True,
              "hook_focus": "right", "broll_snap": False, "focus_cap": 0.62, "split_fit": 1.0,
              "broll_min_t": 3.4, "lock_dfh": 0.15, "broll_hard": True,
              "bleep": [[w["s"] - 0.02, w["e"] + 0.02] for w in W if w["w"].lower().strip(",.?!").startswith("nigg")]})
    s["broll"] = [dict({"from": edl[i][0], "to": edl[j][1], "file": C10 + "/stock/" + f, "offset": off, "style": "full"},
                       **({"pad_out": 0.17} if len(b) < 5 else b[4])) for b in c.get("broll", []) for i, j, f, off in [b[:4]]]
    s["segments"] = s["edl"]
    cov = [(edl[b[0]][0], edl[b[1]][1]) for b in c.get("broll", [])]
    for h0, h1 in G.get(name, []):
        for a, b in edl:
            x0, x1 = max(a, h0), min(b, h1)
            if x1 > x0 and not any(c0 <= x0 and x1 <= c1 for c0, c1 in cov):
                print(f"  !! GARY SHOT {h0}-{h1} visible {x0:.2f}-{x1:.2f} in piece {a}-{b}")
    s.update(c.get("extra", {}))
    for d in ("specs", "edl", "out", "logs"): os.makedirs(f"{C10}/{d}", exist_ok=True)
    json.dump(edl, open(f"{C10}/edl/{name}.json", "w"))
    json.dump(s, open(f"{C10}/specs/{name}.json", "w"), indent=1)
    dur = sum(b - a for a, b in edl) / s["speed"]
    txt = " ".join(w["w"] for w in W if any(a - 0.01 <= w["s"] <= b + 0.01 for a, b in edl))
    print(name, len(edl), "pieces", f"{dur:.1f}s", "" if 30.5 <= dur <= 88 else "!! OUTSIDE 30-90 s", "::", txt)
