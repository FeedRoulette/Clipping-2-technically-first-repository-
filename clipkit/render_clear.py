"""Render a spec, then GUARANTEE the captions never touch the face (user rule Dec 7: not even the chin).
If the render's face log shows the caption reaching into the chin, push captions down by that amount + 15 px
(chin_off) and render again (max 2 retries). usage: python3 render_clear.py SPEC.json"""
import json, subprocess, sys
from pathlib import Path
spec_p = Path(sys.argv[1]); code = Path(__file__).parent
for attempt in range(3):
    subprocess.run([sys.executable, str(code / "make3.py"), str(spec_p)], check=True)
    spec = json.load(open(spec_p))
    log = json.load(open(str(spec["out"]) + ".faces.json"))
    intr, n = log.get("max_chin_intrusion_px", -999), len(log.get("caption_on_face", []))
    print(f"render_clear: attempt {attempt + 1}: caption-on-face frames {n}, worst chin intrusion {intr} px", flush=True)
    if spec.get("chin_lock"):
        print("render_clear: chin_lock set (beard false-flags checked by eye) - keeping chin_off", flush=True); break
    if n == 0 and intr <= 0:
        print("render_clear: CLEAR of the face", flush=True); break
    spec["chin_off"] = float(spec.get("chin_off", -30)) + max(intr, 20) + 15
    json.dump(spec, open(spec_p, "w"), indent=1)
    print(f"render_clear: chin_off -> {spec['chin_off']}", flush=True)
else:
    print("render_clear: STILL TOUCHING after 3 renders - shrink fit / lower head_gap by hand", flush=True)
