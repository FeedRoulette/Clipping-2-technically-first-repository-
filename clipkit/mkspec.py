import json, sys
"""mkspec.py NAME  -> builds specs/NAME.json from the clip table below (make3 default style, Dec 15 rules)."""
C5 = "/tmp/claude-0/v2/c5"; ST = "/home/user/Clipping-2-technically-first-repository-/clipkit/assets/stock/"
MU = "/home/user/Clipping-2-technically-first-repository-/clipkit/assets/music/"
def kw(ws): return sorted({w + p for w in ws for p in ["", ",", ".", "?", "!"]})
CLIPS = json.load(open(f"{C5}/clips.json"))
def build(name):
    c = CLIPS[name]
    s = json.load(open("/tmp/claude-0/v2/g1_v6_g_salt.json"))
    s.update({"name": name, "src": c["src"], "words": c["words"], "edl": json.load(open(f"{C5}/edl/{name}.json")),
              "music": MU + c.get("music", "587.mp3"), "theme": {"accent": c["accent"]},
              "hook_lines": [[c["hook"][0], "white"], [c["hook"][1], "accent"]], "keywords": kw(c["keywords"]),
              "broll": [{"from": a, "to": b, "file": ST + f, "offset": o, "style": "full"} for a, b, f, o in c["broll"]],
              "emoji_pops": [{"at": t, "emoji": e} for t, e in c["emoji"]], "fixes": c.get("fixes", []),
              "out": f"{C5}/out/{name}.mp4", "start_bing": "586", "start_bing_vol": 0.6, "max_len": 41, "min_len": 15,
              "fit": 0.8, "head_gap": c.get("head_gap", 60), "chin_off": c.get("chin_off", -60), "lock_dx": c.get("lock_dx", 0.05), "chin_lock": True,
              "sr": False, "fix_edges": False, "broll_min_t": 3.4, "speed": 1.1})
    s["segments"] = s["edl"]
    for k in ("drop_at", "punch"): s[k] = []
    s.update(c.get("extra", {}))
    json.dump(s, open(f"{C5}/specs/{name}.json", "w"), indent=1)
for n in sys.argv[1:]: build(n)
