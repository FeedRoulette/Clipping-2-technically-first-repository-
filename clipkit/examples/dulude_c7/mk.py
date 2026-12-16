"""mk.py NAME... -> c7/specs/NAME.json from c7/clips.json + c7/edl/NAME.json (Dec 16 defaults: person higher,
louder bell, emoji under captions, stutter repair on, ghost captions chosen automatically by render_clear)."""
import json, sys
C7 = "/tmp/claude-0/v2/c7"; ST = "/home/user/Clipping-2-technically-first-repository-/clipkit/assets/stock/"
MU = "/home/user/Clipping-2-technically-first-repository-/clipkit/assets/music/"
def kw(ws): return sorted({w + p for w in ws for p in ["", ",", ".", "?", "!"]})
C = json.load(open(f"{C7}/clips.json"))
for name in sys.argv[1:]:
    c = C[name]
    s = json.load(open("/tmp/claude-0/v2/g1_v6_g_salt.json"))
    s.update({"name": name, "src": c["src"], "words": c["words"], "edl": json.load(open(f"{C7}/edl/{name}.json")),
              "music": MU + c["music"], "theme": {"accent": c["accent"]},
              "hook_lines": [[c["hook"][0], "white"], [c["hook"][1], "accent"]], "keywords": kw(c["keywords"]),
              "broll": [dict({"from": b[0], "to": b[1], "file": ST + b[2], "offset": b[3], "style": "full"}, **(b[4] if len(b) > 4 else {})) for b in c["broll"]],
              "emoji_pops": [{"at": t, "emoji": e} for t, e in c["emoji"]], "fixes": [],
              "out": f"{C7}/out/{name}.mp4", "start_bing": "586", "start_bing_vol": 0.9, "max_len": 41, "min_len": 15,
              "fit": 0.8, "head_gap": 15, "chin_off": 110, "lock_dx": 0.05, "chin_lock": True, "emoji_dy": 820,
              "hook_focus": "right", "broll_snap": False, "focus_cap": 0.3, "dedupe": True,
              "sr": False, "fix_edges": False, "broll_min_t": 3.4, "speed": 1.1})
    s["segments"] = s["edl"]
    for k in ("drop_at", "punch"): s[k] = []
    s.update(c.get("extra", {}))
    json.dump(s, open(f"{C7}/specs/{name}.json", "w"), indent=1)
    print(name, len(s["edl"]), "pieces")
