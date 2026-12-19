"""patch.py SRC OUT a,b,d [a,b,d ...]: replace the picture in [a,b) with the source picture from [d, d+b-a) (speaker's own camera),
audio untouched. Used to cover listener cutaways under the speaker's words with real episode footage (no stock allowed)."""
import subprocess, sys
src, out, wins = sys.argv[1], sys.argv[2], [tuple(map(float, w.split(","))) for w in sys.argv[3:]]
inp, fc, last = ["-i", src], [], "[0:v]"
for k, (a, b, d) in enumerate(wins):
    inp += ["-ss", f"{d:.3f}", "-t", f"{b - a + 0.2:.3f}", "-i", src]
    fc.append(f"[{k + 1}:v]setpts=PTS-STARTPTS+{a:.3f}/TB[d{k}]")
    fc.append(f"{last}[d{k}]overlay=enable='between(t,{a:.3f},{b:.3f})':eof_action=pass[v{k}]")
    last = f"[v{k}]"
subprocess.run(["ffmpeg", "-v", "error", "-y", *inp, "-filter_complex", ";".join(fc), "-map", last, "-map", "0:a",
                "-c:v", "libx264", "-crf", "16", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "copy", out], check=True)
print("patched", out, wins)
