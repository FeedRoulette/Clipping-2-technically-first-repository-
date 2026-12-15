"""outro.py SPEC.json -- appends a calm end card ("LIKE FOR MORE INSIGHTS") AFTER the clip's last word.
The base clip is untouched: the tail starts from the clip's final frame, softly blurs + darkens the middle band
(hook at the top and the handle logo stay sharp), and fades in a serif card with a thin rule that draws outward.
No zoom, no movement. Music continues from where the clip's music was (renderer writes OUT.meta.json) and fades out.
spec["outro"] = {"text": ["LIKE FOR MORE", "insights"], "secs": 2.0, "colors": {...}}  (all optional)"""
import sys, json, subprocess, math
from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

CODE = Path(__file__).parent
spec = json.load(open(sys.argv[1]))
o = spec.get("outro") or {}
out = Path(spec["out"])
meta = json.load(open(str(out) + ".meta.json"))
SECS = float(o.get("secs", 0.75))   # user: "you see it and it's gone" -- under a second, long enough to read 4 words
OW, OH = 1080, 1920
fr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=r_frame_rate",
                     "-of", "csv=p=0", str(out)], capture_output=True, text=True).stdout.strip()
num, den = (int(x) for x in fr.split("/"))
FPS = num / den
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(out)],
                           capture_output=True, text=True).stdout)
raw = subprocess.run(["ffmpeg", "-v", "error", "-sseof", "-0.2", "-i", str(out), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
                     capture_output=True).stdout
last = np.frombuffer(raw, np.uint8).reshape(-1, OH, OW, 3)[-1].astype(np.float32)

cream = tuple(o.get("cream", [242, 235, 221]))
tan = tuple(o.get("accent", spec.get("theme", {}).get("accent", [196, 164, 120])))
top_line, low_line = o.get("text", ["LIKE FOR MORE", "insights"])
fb = ImageFont.truetype(str(CODE / "fonts" / "EBGaramond12-Bold.ttf"), 92)
fi = ImageFont.truetype(str(CODE / "fonts" / "EBGaramond12-Italic.ttf"), 128)

def spaced(draw, text, font, cy, fill, track=10):
    ws = [draw.textlength(c, font=font) for c in text]
    total = sum(ws) + track * (len(text) - 1)
    x = (OW - total) / 2
    for c, w in zip(text, ws):
        draw.text((x, cy), c, font=font, fill=fill, anchor="lm")
        x += w + track
    return total

# card layers (RGBA), drawn once
CY = int(o.get("cy", 900))
txt = Image.new("RGBA", (OW, OH), (0, 0, 0, 0))
d = ImageDraw.Draw(txt)
w1 = spaced(d, top_line, fb, CY - 70, cream + (255,), 12)
d.text((OW / 2, CY + 55), low_line, font=fi, fill=tan + (255,), anchor="mm")
sh = txt.copy()   # soft shadow for legibility
sh_a = np.asarray(sh)[:, :, 3].astype(np.float32)
sh_a = cv2.GaussianBlur(sh_a, (0, 0), 9) * 0.75
TXT = np.asarray(txt).astype(np.float32)
RULE_Y = (CY - 145, CY + 150)
RULE_W = max(w1, 420) / 2 + 40

# whole frame blurs + darkens (a partial band left hard seams); the handle logo is re-placed sharp on top
lg = spec.get("logo") or {}
LOGO = None
if lg.get("file"):
    li = Image.open(lg["file"]).convert("RGBA")
    lw = int(lg.get("width", 520)); li = li.resize((lw, int(li.height * lw / li.width)), Image.LANCZOS)
    LOGO = (li, int(OW / 2 - lw / 2), int(float(lg.get("cy", 1560)) - li.height / 2))
band = 1.0
blurred = cv2.GaussianBlur(last, (0, 0), 26)
gray = cv2.cvtColor(blurred.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)[:, :, None]

ss = lambda u: (lambda v: v * v * (3 - 2 * v))(min(1.0, max(0.0, u)))
N = int(round(SECS * FPS))
tail = out.with_suffix(".tail.mp4")
enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{OW}x{OH}",
                        "-r", fr, "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "14", "-pix_fmt", "yuv420p", str(tail)],
                       stdin=subprocess.PIPE)
for i in range(N):
    t = i / FPS
    k = ss(t / 0.10)                                             # near-instant blur cut
    desat = blurred * 0.55 + gray * 0.45                        # calm, slightly desaturated
    bg = last * (1 - k * band) + (desat * 0.42) * (k * band)   # blur + darken only the middle band
    img = Image.fromarray(cv2.cvtColor(np.clip(bg, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)).convert("RGBA")
    a = ss((t - 0.04) / 0.10)
    if a > 0:
        arr = np.asarray(img).astype(np.float32)
        sa = (sh_a * a / 255.0)[:, :, None]
        arr[:, :, :3] = arr[:, :, :3] * (1 - sa)
        ta = (TXT[:, :, 3:4] / 255.0) * a
        arr[:, :, :3] = arr[:, :, :3] * (1 - ta) + TXT[:, :, :3] * ta
        img = Image.fromarray(arr.astype(np.uint8))
    r = ss((t - 0.06) / 0.18)
    if r > 0:
        dr = ImageDraw.Draw(img)
        hw = RULE_W * r
        for ry in RULE_Y:
            dr.rectangle([OW / 2 - hw, ry - 1, OW / 2 + hw, ry + 1], fill=tan + (int(255 * a),))
        dr.ellipse([OW / 2 - 5, RULE_Y[1] - 5, OW / 2 + 5, RULE_Y[1] + 5], fill=tan + (int(255 * r),))
    if LOGO is not None:
        img.alpha_composite(LOGO[0], (LOGO[1], LOGO[2]))
    enc.stdin.write(cv2.cvtColor(np.asarray(img.convert("RGB")), cv2.COLOR_RGB2BGR).tobytes())
enc.stdin.close(); enc.wait()

# audio tail: the same music, continuing where the clip's music was, fading out
aud = out.with_suffix(".tail.m4a")
tm = Path(str(out) + ".tailmusic.wav")
if tm.exists():      # renderer wrote the continuous music bed's end-card part (+4 dB ramp already applied)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(tm), "-t", f"{SECS:.3f}", "-af",
                    f"apad=whole_dur={SECS:.3f},afade=t=out:st={max(0, SECS - 0.25):.3f}:d=0.25", "-c:a", "aac", "-b:a", "192k", str(aud)], check=True)
else:
    mdb = spec.get("music_db", -25)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{meta['mstart'] + meta['tot']:.3f}", "-stream_loop", "-1", "-i", meta["music"],
                    "-t", f"{SECS:.3f}", "-af", f"aformat=sample_rates=48000,aformat=channel_layouts=stereo,loudnorm=I={mdb}:TP=-6,"
                    f"afade=t=in:d=0.04,afade=t=out:st={max(0, SECS - 0.35):.3f}:d=0.35", "-c:a", "aac", "-b:a", "192k", str(aud)], check=True)
final = out.with_suffix(".outro.mp4")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(out), "-i", str(tail), "-i", str(aud), "-filter_complex",
                "[0:v][1:v]concat=n=2:v=1:a=0[v];[0:a][2:a]concat=n=2:v=0:a=1[a]", "-map", "[v]", "-map", "[a]",
                "-r", fr,   # FINAL EXPORT - mandatory YT Shorts flags (Dec 15 rule): never -c copy, never aresample=async
                "-c:v", "libx264", "-crf", "18", "-preset", "fast", "-pix_fmt", "yuv420p",
                "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", str(final)], check=True)
final.replace(out)
tail.unlink(); aud.unlink()
print("outro added", out, round(dur + SECS, 2), "s")
