"""build clip specs from a template: python3 epspec.py specs.json   (a list of {name, ...overrides})"""
import json, sys
V = "/tmp/claude-0/v2/"
for o in json.load(open(sys.argv[1])):
    name = o.pop("name")
    d = json.load(open(V + "v4_n1_conf.json"))
    for k in ("lock_edges", "logo", "broll", "emoji_pops", "keywords", "hook_emoji"):
        d.pop(k, None)
    d.update({"grade": [1.06, 4, 0.95, 1.1], "hook_max": 150, "start_bing": "snapD", "edit": "v3", "max_len": 38})
    d.update(o)
    d["segments"] = d["edl"]
    for b in d.get("broll", []):
        if not b["file"].startswith("/"):
            b["file"] = V + "stock/" + b["file"] + ".mp4"
    if not d["words"].startswith("/"):
        d["words"] = V + d["words"] + ".aligned.json"
    if not str(d["music"]).startswith("/"):
        d["music"] = V + "music/" + str(d["music"]) + ".mp3"
    d["out"] = V + "out32/" + d.pop("outname") + ".mp4"
    d["name"] = name
    json.dump(d, open(V + name + ".json", "w"), indent=1)
    print("wrote", name, round(sum(b - a for a, b in d["edl"]), 1), "s")
