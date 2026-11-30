"""Look closely at a moment: a contact sheet of frames around time T, with timestamps burned in.
usage: python3 peek.py VIDEO T OUT.jpg [--before 3] [--after 3] [--fps 4]
Use it to find the exact frame the crazy thing happens (for "replay" from/to and "punch" at)."""
import argparse, math, subprocess

ap = argparse.ArgumentParser()
ap.add_argument("video"); ap.add_argument("t", type=float); ap.add_argument("out")
ap.add_argument("--before", type=float, default=3.0); ap.add_argument("--after", type=float, default=3.0)
ap.add_argument("--fps", type=float, default=4.0)
a = ap.parse_args()
ss = max(0.0, a.t - a.before)
n = int(math.ceil((a.t + a.after - ss) * a.fps))
cols = 6 if n > 12 else 4
rows = int(math.ceil(n / cols))
vf = (f"fps={a.fps},scale=300:-2,drawtext=text='%{{pts\\:flt\\:{ss:.2f}}}':x=6:y=6:fontsize=22:fontcolor=yellow:"
      f"box=1:boxcolor=black@0.6,tile={cols}x{rows}")
r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{ss:.3f}", "-i", a.video, "-t", f"{a.t + a.after - ss:.3f}",
                    "-vf", vf, "-frames:v", "1", a.out], capture_output=True, text=True)
if r.returncode:   # no drawtext in this ffmpeg build: plain sheet, frames are 1/fps apart starting at ss
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{ss:.3f}", "-i", a.video, "-t", f"{a.t + a.after - ss:.3f}",
                    "-vf", f"fps={a.fps},scale=300:-2,tile={cols}x{rows}", "-frames:v", "1", a.out], check=True)
    print(f"(no timestamps) frame k = {ss:.2f} + k/{a.fps} s")
print("wrote", a.out)
