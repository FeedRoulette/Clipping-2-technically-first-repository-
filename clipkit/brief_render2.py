"""brief2.py SPEC.json -- our style inside the brief's boxed layout (MyPip round 2, Dec 14).
Black 1080x1920. Source cropped to 4:3 around the speaker (one fixed crop PER SHOT: no jitter) in a box,
our Anton 2-line boxed hook above it (white box + yellow box, slight tilt), our Montserrat Black word-box
captions (~70% of our usual size) under it. Optional pitch-footage b-roll (click in / swoosh out) and emoji pops.
spec: {src, edl, speed, hook:[l1,l2], out, phrase_fixes, keywords, broll:[[out_t0,out_t1,src_t]], emojis:[[t,name]]}"""
import json, os, re, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

spec = json.load(open(sys.argv[1]))
SRC, EDL, SP, OUT = spec["src"], spec["edl"], spec.get("speed", 1.1), spec["out"]
work = OUT[:-4] + "_work"; os.makedirs(work, exist_ok=True)
FPS_IN = 30000 / 1001; FPS = FPS_IN * SP
W, H = 1080, 1920
BW, BH = 1080, 810                       # 4:3 box
CODE = "/tmp/claude-0/v2/code"; FONTS = f"{CODE}/fonts"
HOOK_FONT, CAP_FONT = f"{FONTS}/Anton-Regular.ttf", f"{FONTS}/Montserrat-Black.ttf"
YEL = (255, 214, 0)
SH = [float(x) for x in open("/tmp/claude-0/v2/mypip/work/shots.txt")]

# ---------------------------------------------------------------- 1. cut + speed (hold frames at shot edges)
cut = f"{work}/cut.mp4"
args, fc, cat = ["ffmpeg", "-v", "error", "-y"], [], ""
for i, (a, b) in enumerate(EDL):
    args += ["-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", SRC]
    d = b - a
    s0 = max([x for x in SH if a < x < a + 0.35] or [a]); s1 = min([x for x in SH if b - 0.35 < x < b] or [b])
    hold = ""
    if s0 > a: hold += f",trim=start={s0-a+0.02:.3f},setpts=PTS-STARTPTS,tpad=start_duration={s0-a+0.02:.3f}:start_mode=clone"
    if s1 < b: hold += f",trim=end={s1-a-0.02:.3f},tpad=stop_duration={b-s1+0.05:.3f}:stop_mode=clone,trim=duration={d:.3f}"
    fc.append(f"[{i}:v]setpts=PTS-STARTPTS,fps={FPS_IN}{hold}[v{i}]")
    fc.append(f"[{i}:a]asetpts=PTS-STARTPTS,afade=t=in:d=0.008,afade=t=out:st={d-0.010:.3f}:d=0.010[a{i}]")
    cat += f"[v{i}][a{i}]"
fc.append(f"{cat}concat=n={len(EDL)}:v=1:a=1[vc][ac]")
fc.append(f"[vc]setpts=PTS/{SP}[vs]")
fc.append(f"[ac]atempo={SP},loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[as]")
args += ["-filter_complex", ";".join(fc), "-map", "[vs]", "-map", "[as]", "-r", f"{FPS:.4f}",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-c:a", "pcm_s16le", cut.replace(".mp4", ".mkv")]
cut = cut.replace(".mp4", ".mkv")
subprocess.run(args, check=True)
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", cut],
                           capture_output=True, text=True).stdout)
NF = int(round(dur * FPS))

# ---------------------------------------------------------------- 2. words of the cut audio (+ fixes)
wj = f"{work}/words.json"
if not os.path.exists(wj) or spec.get("retx"):
    from faster_whisper import WhisperModel
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", cut, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                         capture_output=True).stdout
    au = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    m = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8")
    segs, _ = m.transcribe(au, language="en", word_timestamps=True, beam_size=5, condition_on_previous_text=False,
                           initial_prompt="MyPip, Dragons' Den, Michele, Arlene, vibe coding, PhDs, hackathons, $100,000, 5%.")
    json.dump([{"w": w.word.strip(), "s": round(w.start, 3), "e": round(w.end, 3)} for s in segs for w in s.words],
              open(wj, "w"), indent=0)
M = []
for w in json.load(open(wj)):
    t = w["w"]
    if M and (t[:1] in ",%" or (t.startswith("-") and len(t) > 1)):
        M[-1]["w"] += t; M[-1]["e"] = w["e"]; continue
    M.append(dict(w))
def _n(t): return re.sub(r"[^\w$%']", "", t or "").lower()
for old, new in spec.get("phrase_fixes", []):
    ow = [_n(x) for x in old.split()]; nw = new.split()
    for i in range(len(M) - len(ow) + 1):
        if [_n(x["w"]) for x in M[i:i + len(ow)]] == ow:
            if len(nw) == len(ow):
                for k, x in enumerate(nw): M[i + k]["w"] = x
            elif not nw:
                for k in range(len(ow)): M[i + k]["w"] = None
            else:   # spread the new words evenly over the old words' span
                s0, e0 = M[i]["s"], M[i + len(ow) - 1]["e"]; st = (e0 - s0) / len(nw)
                rep = [{"w": x, "s": round(s0 + k * st, 3), "e": round(s0 + (k + 1) * st, 3)} for k, x in enumerate(nw)]
                for k in range(len(ow)): M[i + k]["w"] = None
                M[i]["rep"] = rep
M = [x for w in M for x in (w.pop("rep") if "rep" in w else ([w] if w["w"] else []))]
FIX = {"michelle": "Michele", "mypip": "MyPip", "ipod": "iPad", "phds": "PhDs"}
def cap_text(t):
    t = t.strip()
    core = re.sub(r"[^\w']", "", t).lower()
    if core in FIX: return re.sub(r"[\w']+", FIX[core], t, count=1).rstrip(".,!?")
    return t.upper().rstrip(".,!?") if not re.fullmatch(r"[$\d,.%]+", t) else t.rstrip(".,")
json.dump(M, open(f"{work}/words_used.json", "w"), indent=0)
print("WORDS:", " ".join(w["w"] for w in M))

# ---------------------------------------------------------------- 3. graphics
_fc = {}
def font(p, s):
    if (p, s) not in _fc: _fc[(p, s)] = ImageFont.truetype(p, s)
    return _fc[(p, s)]

def shadowed(im, blur=8, off=(5, 8), strength=0.65):
    a = im.split()[3].filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * strength))
    out = Image.new("RGBA", (im.width + 40, im.height + 40), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 255)); sh.putalpha(a)
    out.alpha_composite(sh, (20 + off[0], 20 + off[1])); out.alpha_composite(im, (20, 20))
    return out

def render_hook(lines, max_size=104):
    imgs = []
    for i, t in enumerate(lines):
        size = max_size
        while size > 56:
            if font(HOOK_FONT, size).getlength(t) + 70 <= 980: break
            size -= 2
        f = font(HOOK_FONT, size)
        top, bot = f.getbbox("HGQ")[1], f.getbbox("HGQ")[3]
        cap_h = bot - top; px, py = 30, int(size * 0.14)
        w, h = int(f.getlength(t) + 2 * px), cap_h + 2 * py
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        bg = (255, 255, 255, 255) if i == 0 else YEL + (255,)
        d.rounded_rectangle([0, 0, w - 1, h - 1], radius=int(size * 0.2), fill=bg)
        d.text((px, py - top), t, font=f, fill=(0, 0, 0))
        imgs.append(im)
    gap = 12
    bw = max(i.width for i in imgs); bh = sum(i.height for i in imgs) + gap * (len(imgs) - 1)
    block = Image.new("RGBA", (bw, bh), (0, 0, 0, 0)); y = 0
    for im in imgs: block.alpha_composite(im, ((bw - im.width) // 2, y)); y += im.height + gap
    return shadowed(block).rotate(-2, resample=Image.BICUBIC, expand=True)

KW = {k.upper() for k in spec.get("keywords", [])}
_cc = {}
def render_caption(ci, toks, active):
    if (ci, active) in _cc: return _cc[(ci, active)]
    base = spec.get("cap_size", 110)
    f0 = font(CAP_FONT, base); total = sum(f0.getlength(t) for t in toks) + f0.getlength(" ") * (len(toks) - 1)
    size = int(base * min(1.0, 940 / max(total, 1))); f = font(CAP_FONT, size)
    space = f.getlength(" "); widths = [f.getlength(t) for t in toks]; padx = int(size * 0.16)
    w = int(sum(widths) + space * (len(toks) - 1) + 2 * padx * len(toks) + 60); h = int(size * 1.8)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x = 30; sw = max(6, int(size * 0.085))
    for j, (t, tw) in enumerate(zip(toks, widths)):
        cx = x + padx + tw / 2
        if j == active:
            bb = d.textbbox((cx, h / 2), t, font=f, anchor="mm")
            d.rounded_rectangle([bb[0] - padx, bb[1] - int(size * 0.15), bb[2] + padx, bb[3] + int(size * 0.15)],
                                radius=int(size * 0.2), fill=YEL + (255,))
            d.text((cx, h / 2), t, font=f, anchor="mm", fill=(0, 0, 0))
        else:
            plain = re.sub(r"[^A-Z0-9$]", "", t.upper())
            d.text((cx, h / 2), t, font=f, anchor="mm", fill=YEL if plain in KW else (255, 255, 255),
                   stroke_width=sw, stroke_fill=(0, 0, 0))
        x += tw + space + 2 * padx
    out = shadowed(im, blur=6, off=(4, 7), strength=0.6)
    _cc[(ci, active)] = np.array(out)
    return _cc[(ci, active)]

# chunks: <= 2 words / 12 chars, break on punctuation or a gap
chunks, cur = [], []
for w in M:
    if cur:
        n = sum(len(cap_text(x["w"])) + 1 for x in cur) + len(cap_text(w["w"]))
        if len(cur) >= 2 or n > 12 or w["s"] - cur[-1]["e"] > 0.25 or re.search(r"[.?!,]$", cur[-1]["w"]):
            chunks.append(cur); cur = []
    cur.append(w)
if cur: chunks.append(cur)
cap_events = []   # (t0, t1, ci, active)
for ci, ch in enumerate(chunks):
    nxt = chunks[ci + 1][0]["s"] if ci + 1 < len(chunks) else dur
    end = min(nxt, ch[-1]["e"] + 0.6) if ci + 1 < len(chunks) else dur
    for j, w in enumerate(ch):
        t0 = 0 if (ci == 0 and j == 0) else w["s"]
        t1 = ch[j + 1]["s"] if j + 1 < len(ch) else end
        cap_events.append((t0, t1, ci, j))
TOKS = [[cap_text(w["w"]) for w in ch] for ch in chunks]

# ---------------------------------------------------------------- 4. per-shot crop (4:3, fixed per shot)
sc = subprocess.run(["ffmpeg", "-hide_banner", "-i", cut, "-vf", "scale=320:-1,select='gt(scene,0.3)',showinfo",
                     "-an", "-f", "null", "-"], capture_output=True, text=True).stderr
cuts = [0.0] + [float(x) for x in re.findall(r"pts_time:([0-9.]+)", sc)] + [dur]
det = cv2.FaceDetectorYN.create(f"{CODE}/yunet.onnx", "", (960, 540), 0.88, 0.3, 50)
def grab(t, path=cut, w=960, h=540):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", path, "-frames:v", "1", "-vf",
                          f"scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(h, w, 3)
CW = 1440  # 4:3 crop width at 1080 height
def crop_x(faces):
    if not len(faces): return (1920 - CW) // 2
    fs = sorted(faces, key=lambda f: -f[2] * f[3])
    big = fs[0]; keep = [f for f in fs if f[2] * f[3] >= 0.45 * big[2] * big[3]]
    x1 = min(f[0] for f in keep) * 2; x2 = max(f[0] + f[2] for f in keep) * 2
    cx = (x1 + x2) / 2 if (x2 - x1) <= CW - 160 else (big[0] + big[2] / 2) * 2
    return int(np.clip(cx - CW / 2, 0, 1920 - CW))
shot_x = []
for t0, t1 in zip(cuts, cuts[1:]):
    faces = []
    for q in (0.3, 0.5, 0.7):
        im = grab(t0 + (t1 - t0) * q)
        _, f = det.detect(im)
        if f is not None: faces += [list(x[:4]) for x in f]
    # use the sample with the most consistent faces: just pool them
    cx_ = crop_x(faces)
    # lowest chin inside the crop, in output pixels (faces are at 960x540 -> x2 to source px)
    fb = [600 + (f[1] + f[3]) * 2 * 810 / 1080 for f in faces
          if f[0] * 2 + f[2] * 2 > cx_ and f[0] * 2 < cx_ + 1440 and f[3] >= 40
          and f[2] * f[3] >= 0.4 * max(g[2] * g[3] for g in faces)]
    shot_x.append((t0, t1, cx_, max(fb) if fb else 0))
json.dump([[float(v) for v in r] for r in shot_x], open(f"{work}/shots.json", "w"))
print("shots:", [(round(a, 2), x, int(fb)) for a, b, x, fb in shot_x])
def xat(t):
    t += 0.5 / FPS          # scene pts vs frame index rounding: never switch the crop a frame late
    for a, b, x, _ in shot_x:
        if a <= t < b: return x
    return shot_x[-1][2]
CAP_MID = spec.get("cap_y", 1190)      # captions up near the middle, under the chin (user, Dec 14)
def capy(t):
    t += 0.5 / FPS
    for a, b, x, fb in shot_x:
        if a <= t < b: return int(min(1505, max(CAP_MID, fb + 95)))
    return CAP_MID

# ---------------------------------------------------------------- 5. compose frames
hook = render_hook(spec["hook"], spec.get("hook_max", 104))
BOX_Y = spec.get("box_y", 600)
base = Image.new("RGBA", (W, H), (0, 0, 0, 255))
hy = BOX_Y - hook.height + 26
base.alpha_composite(hook, ((W - hook.width) // 2, max(150, hy)))
base = np.array(base.convert("RGB"))[:, :, ::-1].copy()
CAP_CY = BOX_Y + BH + spec.get("cap_gap", 95)
EMO = {}
for t, name in spec.get("emojis", []):
    e = Image.open(f"{CODE}/emoji/{name}.png").convert("RGBA")
    EMO[(t, name)] = e
BR = spec.get("broll", [])
def reader(path, ss=None, dur_=None):
    a = ["ffmpeg", "-v", "error"]
    if ss is not None: a += ["-ss", f"{ss:.3f}"]
    a += ["-i", path]
    if dur_ is not None: a += ["-t", f"{dur_:.3f}"]
    a += ["-vf", f"fps={FPS:.4f}", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"]
    return subprocess.Popen(a, stdout=subprocess.PIPE)
def blend(dst, rgba, x, y):
    h, w = rgba.shape[:2]
    x0, y0 = max(0, x), max(0, y); x1, y1 = min(dst.shape[1], x + w), min(dst.shape[0], y + h)
    if x1 <= x0 or y1 <= y0: return
    src = rgba[y0 - y:y1 - y, x0 - x:x1 - x]
    al = src[:, :, 3:4].astype(np.float32) / 255
    dst[y0:y1, x0:x1] = (src[:, :, 2::-1] * al + dst[y0:y1, x0:x1] * (1 - al)).astype(np.uint8)

rd = reader(cut)
brd = {i: None for i in range(len(BR))}
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                        "-r", f"{FPS:.4f}", "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17",
                        "-pix_fmt", "yuv420p", f"{work}/video.mp4"], stdin=subprocess.PIPE)
FS = 1920 * 1080 * 3
for n in range(NF):
    t = n / FPS
    buf = rd.stdout.read(FS)
    if len(buf) < FS: break
    fr = np.frombuffer(buf, np.uint8).reshape(1080, 1920, 3)
    for i, (b0, b1, st) in enumerate(BR):
        if b0 <= t < b1:
            if brd[i] is None: brd[i] = reader(SRC, st, (b1 - b0) * SP + 1)
            bb = brd[i].stdout.read(FS)
            if len(bb) == FS: fr = np.frombuffer(bb, np.uint8).reshape(1080, 1920, 3)
            x = None
            break
    else:
        x = xat(t)
    if x is None: x = int(np.clip(BR[i][3] if len(BR[i]) > 3 else (1920 - CW) // 2, 0, 1920 - CW))
    canvas = base.copy()
    canvas[BOX_Y:BOX_Y + BH] = cv2.resize(fr[:, x:x + CW], (BW, BH), interpolation=cv2.INTER_AREA)
    for t0, t1, ci, j in cap_events:
        if t0 <= t < t1:
            im = render_caption(ci, TOKS[ci], j)
            cy = capy(t) if x is not None else CAP_MID
            blend(canvas, im, (W - im.shape[1]) // 2, cy - im.shape[0] // 2)
            break
    for (te, name), e in EMO.items():
        if te <= t < te + 1.1:
            k = min(1.0, (t - te) / 0.12); s = int(170 * (0.6 + 0.4 * k) * (1.08 if 0.12 <= t - te < 0.2 else 1.0))
            em = np.array(e.resize((s, s), Image.LANCZOS))
            blend(canvas, em, W - 60 - s, BOX_Y + 40)
    enc.stdin.write(canvas.tobytes())
enc.stdin.close(); enc.wait(); rd.kill()
for r in brd.values():
    if r: r.kill()

# ---------------------------------------------------------------- 6. audio (+ b-roll click in / swoosh out) and mux
ain = ["-i", f"{work}/video.mp4", "-i", cut]
fl, mix = [], "[1:a]"
k = 2
for b0, b1, *_ in BR:
    for (tt, f, v) in ((b0 - 0.004, "click", 0.55), (b1 - 0.25, "swoosh", 0.40)):
        ain += ["-i", f"/tmp/claude-0/v2/sfx/{f}.mp3"]
        fl.append(f"[{k}:a]volume={v},adelay={int(max(0, tt) * 1000)}:all=1[s{k}]"); mix += f"[s{k}]"; k += 1
if k > 2:
    fl.append(f"{mix}amix=inputs={k-1}:normalize=0:duration=first[a]"); amap = "[a]"
else:
    amap = "1:a"
cmd = ["ffmpeg", "-v", "error", "-y"] + ain
if fl: cmd += ["-filter_complex", ";".join(fl)]
cmd += ["-map", "0:v", "-map", amap, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", OUT]
subprocess.run(cmd, check=True)
print("done", OUT, f"{dur:.2f}s")
