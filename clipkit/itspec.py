"""build an iTrustCapital clip spec: python3 itspec.py name '<json overrides>'"""
import json, sys
name, o = sys.argv[1], json.loads(sys.argv[2])
S = "/tmp/claude-0/v2/stock/"
d = {"theme": {"accent": [192, 132, 252]}, "music_db": -17, "duck_ratio": 2.5, "speed": 1.0, "jump_zoom": 1.12,
     "bottom_fade": 420, "max_len": 36, "min_len": 10, "edit": "v3", "drop_at": [], "fixes": [], "hook_emoji": None,
     "punch": [], "src": "/tmp/claude-0/drive_dl/itrust/itrust.mp4", "start_bing": "586", "start_bing_vol": 0.45,
     "music": "/tmp/claude-0/v2/music/122.mp3", "emoji_pops": [], "name": name}
d.update(o)
d["words"] = f"/tmp/claude-0/v2/{o['words']}.aligned.json"
d["segments"] = d["edl"]
for b in d.get("broll", []):
    if not b["file"].startswith("/"):
        b["file"] = S + b["file"] + ".mp4"
if o.get("who"):
    d["logo"] = {"file": f"/tmp/claude-0/v2/brand/tag_it_{o['who']}.png", "width": 520, "cy": 1745}
d.pop("who", None)
d["out"] = f"/tmp/claude-0/v2/out24/{o['outname']}.mp4"
d.pop("outname")
json.dump(d, open(f"/tmp/claude-0/v2/{name}.json", "w"), indent=1)
print("wrote", name)
