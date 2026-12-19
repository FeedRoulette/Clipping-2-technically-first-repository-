"""mk8.py NAME... : edl from word pieces (start -0.03 / end +0.06, never into the neighbour word) + spec (c7 style, no stock b-roll)."""
import json, sys
sys.path.insert(0, "/tmp/claude-0/v2/c8")
from clips8 import C, FIX
C8 = "/tmp/claude-0/v2/c8"; MU = "/home/user/Clipping-2-technically-first-repository-/clipkit/assets/music/"
def kw(ws): return sorted({w.strip(",.?!") + p for w in ws for p in ["", ",", ".", "?", "!"]})
for name in sys.argv[1:]:
    c = C[name]; W = json.load(open(f"{C8}/w2/{name}.aligned.json"))
    edl = []
    for a, b in c["pieces"]:
        i = min(range(len(W)), key=lambda k: abs(W[k]["s"] - a)); j = min(range(len(W)), key=lambda k: abs(W[k]["s"] - b))
        s = W[i]["s"] - 0.03; e = W[j]["e"] + 0.06
        if i > 0: s = max(s, W[i - 1]["e"] + 0.01)
        if j + 1 < len(W): e = min(e, W[j + 1]["s"] - 0.01)
        edl.append([round(s, 3), round(e, 3)])
    json.dump(edl, open(f"{C8}/edl/{name}.json", "w"))
    fixes = [[w["s"], FIX[w["w"].lower().strip(",.?!")]] for w in W if w["w"].lower().strip(",.?!") in FIX and FIX[w["w"].lower().strip(",.?!")] != w["w"].upper()]
    s = json.load(open("/tmp/claude-0/v2/g1_v6_g_salt.json"))
    s.update({"name": name, "src": f"{C8}/src/{name}.mp4", "words": f"{C8}/w2/{name}.aligned.json", "edl": edl,
              "music": MU + c["music"], "theme": {"accent": c["accent"]},
              "hook_lines": [[c["hook"][0], "white"], [c["hook"][1], "accent"]], "keywords": kw(c["kw"]),
              "broll": [], "emoji_pops": [{"at": t, "emoji": e} for t, e in c["emoji"]], "fixes": fixes + c.get("fixes", []), "bleep": [[w["s"] - 0.02, w["e"] + 0.02] for w in W if w["w"].lower().startswith(("nigg", "nigger"))],
              "out": f"{C8}/out/{name}.mp4", "start_bing": "586", "start_bing_vol": 0.9, "max_len": 30, "min_len": 10,
              "fit": 0.8, "head_gap": 15, "chin_off": 110, "lock_dx": 0.05, "chin_lock": True, "emoji_dy": 820,
              "hook_focus": "right", "broll_snap": False, "focus_cap": 0.3, "dedupe": True,
              "sr": False, "fix_edges": False, "outro": {"text": ["FOLLOW FOR MORE", "insights"]}, "broll_min_t": 3.4, "speed": 1.1})
    s["segments"] = s["edl"]
    for k in ("drop_at", "punch"): s[k] = []
    s.update(c.get("extra", {}))
    json.dump(s, open(f"{C8}/specs/{name}.json", "w"), indent=1)
    dur = sum(b - a for a, b in edl) / 1.1
    txt = " ".join(w["w"] for w in W if any(a <= (w["s"] + w["e"]) / 2 < b for a, b in edl))
    print(f"{name} {len(edl)} pieces {dur:.1f}s :: {txt}")
