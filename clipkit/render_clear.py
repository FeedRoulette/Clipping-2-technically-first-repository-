"""Render a spec, then make sure the captions don't bury the face.
User rules: Dec 7 "never on the face"; Dec 16 "bring the person higher so the subtitles can go higher; where the
footage can't fit big subtitles AND a clear face, keep ONE style for the whole video: drop the caption background
and use thinner letters so the face shows through" (never switch styles part-way through a clip).
So: render; if captions sit on the face for more than ~0.3 s, re-render the WHOLE clip with cap_style "ghost".
usage: python3 render_clear.py SPEC.json"""
import json, subprocess, sys
from pathlib import Path
spec_p = Path(sys.argv[1]); code = Path(__file__).parent
MAX_FRAMES = 8                    # ~0.3 s of overlap allowed (single-frame detector noise at cuts)
for attempt in range(2):
    subprocess.run([sys.executable, str(code / "render.py"), str(spec_p)], check=True)
    spec = json.load(open(spec_p))
    log = json.load(open(str(spec["out"]) + ".faces.json"))
    intr, n = log.get("max_chin_intrusion_px", -999), len(log.get("caption_on_face", []))
    style = spec.get("cap_style", "box")
    print(f"render_clear: attempt {attempt + 1} ({style}): caption-on-face frames {n}, worst chin intrusion {intr} px", flush=True)
    if n <= MAX_FRAMES:
        print("render_clear: CLEAR of the face", flush=True); break
    if style == "ghost":
        print("render_clear: ghost captions over the face (thin, no box) - accepted by the Dec 16 rule", flush=True); break
    spec["cap_style"] = "ghost"
    json.dump(spec, open(spec_p, "w"), indent=1)
    print("render_clear: captions would cover the face -> whole clip re-rendered with ghost captions", flush=True)
