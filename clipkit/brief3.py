"""brief3.py SPEC.json -- Raw Law Media (Tony Buzbee) brief layout, Dec 14.
Brief allows 4 frames only; the source is 720p, so a full 9:16 crop would be blurry -> 1:1 ROUNDED SQUARE
(the brief's frame 04) in the middle of a black 1080x1920 screen, title text above it (4-8 words, the SAME clean
font as the captions), our word-box captions (brand yellow active word, rest white) right under the chin.
One fixed square crop per source shot (YuNet), no jitter. Bell on frame 0, music bed, our LIKE FOR MORE / insights
end card. No emoji/stickers (brief: "no distracting stickers"). Name tag "TONY BUZBEE" once (brief: identify him).
Logo + handle (mandatory, whole clip incl. end card) are burned in a last pass per platform:
  OUT_ig.mp4 (@rawlawmedia: Instagram/TikTok), OUT_yt.mp4 (@raymakesmedia: YouTube).
spec: {src, shots, edl, speed, hook:[l1,l2], hook_kw, keywords, out, phrase_fixes, broll_src, cover_src,
       name_tag:[t0,t1] (output s), music}"""
import json, os, re, subprocess, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

spec = json.load(open(sys.argv[1]))
SRC, EDL, SP, OUT = spec["src"], spec["edl"], spec.get("speed", 1.1), spec["out"]
work = OUT[:-4] + "_work"; os.makedirs(work, exist_ok=True)
pr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate",
                     "-of", "csv=p=0", SRC], capture_output=True, text=True).stdout.strip().split(",")
SW, SHh = int(pr[0]), int(pr[1]); _n, _d = pr[2].split("/"); FPS_IN = int(_n) / int(_d); FPS = FPS_IN * SP
W, H = 1080, 1920
BS = spec.get("box", 1000); BOX_X = (W - BS) // 2; BOX_Y = spec.get("box_y", 620); RAD = 46
CS = SHh                                   # square crop side in source px
CODE = "/tmp/claude-0/v2/code"; FONTS = f"{CODE}/fonts"
CAP_FONT = f"{FONTS}/Montserrat-Black.ttf"
BRAND = tuple(spec.get("accent", [245, 186, 15]))     # Raw Law yellow (from the logo)
SH = [float(x) for x in open(spec["shots"])]

# ---------------------------------------------------------------- 1. cut + speed (hold frames at shot edges)
cut = f"{work}/cut.mkv"
args, fc, cat = ["ffmpeg", "-v", "error", "-y"], [], ""
DQ = []                                     # piece lengths quantised to whole source frames (no A/V or join drift)
for i, (a, b) in enumerate(EDL):
    args += ["-ss", f"{a:.3f}", "-t", f"{b + 0.2 - a:.3f}", "-i", SRC]   # -ss BEFORE -i (Dec 15 clean-audio)
    nfr = int(round((b - a) * FPS_IN)); d = nfr / FPS_IN; DQ.append(d)
    s0 = max([x for x in SH if a < x < a + 0.5] or [a]); s1 = min([x for x in SH if b - 0.5 < x < b] or [b])
    hold = ""
    if s0 > a: hold += f",trim=start={s0-a+0.03:.3f},setpts=PTS-STARTPTS,tpad=start_duration={s0-a+0.03:.3f}:start_mode=clone"
    if s1 < b: hold += f",trim=end={s1-a-0.03:.3f},tpad=stop_duration={b-s1+0.06:.3f}:stop_mode=clone,trim=duration={d:.3f}"
    fc.append(f"[{i}:v]setpts=PTS-STARTPTS,fps={FPS_IN}{hold},trim=end_frame={nfr},setpts=PTS-STARTPTS[v{i}]")
    fc.append(f"[{i}:a]asetpts=PTS-STARTPTS,atrim=0:{d:.5f},apad=whole_dur={d:.5f},afade=t=in:d=0.008,afade=t=out:st={d-0.010:.3f}:d=0.010[a{i}]")
    cat += f"[v{i}][a{i}]"
fc.append(f"{cat}concat=n={len(EDL)}:v=1:a=1[vc][ac]")
fc.append(f"[vc]setpts=PTS/{SP}[vs]")
# Dec 15: measure the voice loudness first, then apply ONE constant gain (linear loudnorm). The old dynamic
# loudnorm pumped the first ~3 s differently from the rest ("smooshed" openings on Raw Law / MyPip).
_afc = [f for f in fc if f.startswith("[") and f.split("]")[0].endswith(":a")]
_acat = "".join(f"[a{i}]" for i in range(len(EDL)))
_meas = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-v", "info"] + args[3:] + ["-filter_complex", ";".join(_afc + [f"{_acat}concat=n={len(EDL)}:v=0:a=1[ac]",
                       f"[ac]atempo={SP},loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json[am]"]),
                       "-map", "[am]", "-f", "null", "-"], capture_output=True, text=True).stderr
_m = json.loads(_meas[_meas.rindex("{"):_meas.rindex("}") + 1])
LN = (f"loudnorm=I=-14:TP=-1.5:LRA=11:linear=true:measured_I={_m['input_i']}:measured_TP={_m['input_tp']}:"
      f"measured_LRA={_m['input_lra']}:measured_thresh={_m['input_thresh']}:offset={_m['target_offset']}")
fc.append(f"[ac]atempo={SP},{LN}[as]")
args += ["-filter_complex", ";".join(fc), "-map", "[vs]", "-map", "[as]", "-r", f"{FPS:.4f}",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "12", "-c:a", "pcm_s16le", "-ar", "48000", cut]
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
                           initial_prompt=spec.get("vocab", "Tony Buzbee, Houston, jury, verdict, yacht."))
    json.dump([{"w": w.word.strip(), "s": round(w.start, 3), "e": round(w.end, 3)} for s in segs for w in s.words],
              open(wj, "w"), indent=0)
M = []
for w in json.load(open(wj)):
    t = w["w"]
    if not t: continue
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
            else:
                s0, e0 = M[i]["s"], M[i + len(ow) - 1]["e"]; st = (e0 - s0) / len(nw)
                rep = [{"w": x, "s": round(s0 + k * st, 3), "e": round(s0 + (k + 1) * st, 3)} for k, x in enumerate(nw)]
                for k in range(len(ow)): M[i + k]["w"] = None
                M[i]["rep"] = rep
    M = [x for w in M for x in (w.pop("rep") if "rep" in w else ([w] if w["w"] else []))]
FIX = {"buzbee": "Buzbee", "busby": "Buzbee", "buzby": "Buzbee"}
SWEAR = {"fuck": "F*CK", "fucking": "F*CKING", "shit": "SH*T", "bullshit": "BULLSH*T", "bitch": "B*TCH", "motherfucker": "MOTHERF*CKER"}
def cap_text(t):
    t = t.strip()
    core = re.sub(r"[^\w']", "", t).lower()
    if core in SWEAR: return SWEAR[core]
    if core in FIX: return re.sub(r"[\w']+", FIX[core], t, count=1).upper().rstrip(".,!?")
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

HKW = {re.sub(r"[^A-Z0-9$%]", "", k.upper()) for k in spec.get("hook_kw", [])}
def render_hook(lines, max_size=80):
    """Clean title: Montserrat Black (same font as captions), white, key words in brand yellow, centred."""
    size = max_size
    while size > 50 and max(font(CAP_FONT, size).getlength(t) for t in lines) > 960: size -= 2
    f = font(CAP_FONT, size); lh = int(size * 1.18)
    im = Image.new("RGBA", (W, lh * len(lines) + 10), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, t in enumerate(lines):
        words = t.split(" "); sp = f.getlength(" ")
        x = (W - f.getlength(t)) / 2
        for w_ in words:
            col = BRAND if re.sub(r"[^A-Z0-9$%]", "", w_.upper()) in HKW else (255, 255, 255)
            d.text((x, i * lh), w_, font=f, fill=col)
            x += f.getlength(w_) + sp
    return shadowed(im, blur=6, off=(3, 5), strength=0.5)

KW = {re.sub(r"[^A-Z0-9$]", "", k.upper()) for k in spec.get("keywords", [])}
_cc = {}
def render_caption(ci, toks, active):
    if (ci, active) in _cc: return _cc[(ci, active)]
    base = spec.get("cap_size", 78)   # Raw Law admins (Dec 16): smaller captions (was 100)
    f0 = font(CAP_FONT, base); total = sum(f0.getlength(t) for t in toks) + f0.getlength(" ") * (len(toks) - 1)
    size = int(base * min(1.0, 880 / max(total, 1))); f = font(CAP_FONT, size)
    space = f.getlength(" "); widths = [f.getlength(t) for t in toks]; padx = int(size * 0.16)
    w = int(sum(widths) + space * (len(toks) - 1) + 2 * padx * len(toks) + 60); h = int(size * 1.8)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    x = 30; sw = max(6, int(size * 0.085))
    for j, (t, tw) in enumerate(zip(toks, widths)):
        cx = x + padx + tw / 2
        if j == active:
            bb = d.textbbox((cx, h / 2), t, font=f, anchor="mm")
            d.rounded_rectangle([bb[0] - padx, bb[1] - int(size * 0.15), bb[2] + padx, bb[3] + int(size * 0.15)],
                                radius=int(size * 0.2), fill=BRAND + (255,))
            d.text((cx, h / 2), t, font=f, anchor="mm", fill=(0, 0, 0))
        else:
            plain = re.sub(r"[^A-Z0-9$]", "", t.upper())
            d.text((cx, h / 2), t, font=f, anchor="mm", fill=BRAND if plain in KW else (255, 255, 255),
                   stroke_width=sw, stroke_fill=(0, 0, 0))
        x += tw + space + 2 * padx
    out = shadowed(im, blur=6, off=(4, 7), strength=0.6)
    _cc[(ci, active)] = np.array(out)
    return _cc[(ci, active)]

def render_name():
    f = font(f"{FONTS}/Montserrat-Black.ttf", 40)
    t = spec.get("name_text", "TONY BUZBEE"); tw = f.getlength(t)
    im = Image.new("RGBA", (int(tw + 56), 72), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, im.width - 1, im.height - 1], radius=16, fill=(0, 0, 0, 170))
    d.rectangle([0, 14, 7, im.height - 15], fill=BRAND + (255,))
    d.text((32, im.height / 2), t, font=f, anchor="lm", fill=(255, 255, 255))
    return np.array(im)

chunks, cur = [], []
for w in M:
    if cur:
        n = sum(len(cap_text(x["w"])) + 1 for x in cur) + len(cap_text(w["w"]))
        if len(cur) >= 2 or n > 12 or w["s"] - cur[-1]["e"] > 0.25 or re.search(r"[.?!,]$", cur[-1]["w"]):
            chunks.append(cur); cur = []
    cur.append(w)
if cur: chunks.append(cur)
cap_events = []
for ci, ch in enumerate(chunks):
    nxt = chunks[ci + 1][0]["s"] if ci + 1 < len(chunks) else dur
    end = min(nxt, ch[-1]["e"] + 0.6) if ci + 1 < len(chunks) else dur
    for j, w in enumerate(ch):
        t0 = 0 if (ci == 0 and j == 0) else w["s"]
        t1 = ch[j + 1]["s"] if j + 1 < len(ch) else end
        cap_events.append((t0, t1, ci, j))
TOKS = [[cap_text(w["w"]) for w in ch] for ch in chunks]

# ---------------------------------------------------------------- 4. per-shot square crop (fixed per shot)
sc = subprocess.run(["ffmpeg", "-hide_banner", "-i", cut, "-vf", "scale=320:-1,select='gt(scene,0.3)',showinfo",
                     "-an", "-f", "null", "-"], capture_output=True, text=True).stderr
_pb, _c0 = [], 0.0
for dq in DQ: _c0 += dq; _pb.append(_c0 / SP)          # piece boundaries (out s): always a hard cut
_det = [float(x) for x in re.findall(r"pts_time:([0-9.]+)", sc)]
_det = [x for x in _det if min(abs(x - y) for y in _pb) > 0.25]   # detector lags a few frames at joins -> snap to the join
# Dec 16: the scene detector misses some wide<->close cuts mid-piece (l_dad: a close-up shown letterboxed, a wide
# cropped). The source shot list (SH) is exact, so add every source cut that falls inside a piece, mapped to output s.
_sc, _c1 = [], 0.0
for (a, b), dq in zip(EDL, DQ):
    _sc += [(_c1 + x - a) / SP for x in SH if a + 0.5 <= x <= b - 0.5]; _c1 += dq   # nearer an edge the hold moves the cut there
_det = [x for x in _det if min([abs(x - y) for y in _sc] or [9]) > 0.25]
cuts = sorted(set([0.0] + [round(x, 3) for x in _pb[:-1] + _det + _sc] + [dur]))
GW, GH = 960, int(960 * SHh / SW)
det = cv2.FaceDetectorYN.create(f"{CODE}/yunet.onnx", "", (GW, GH), 0.88, 0.3, 50)
k_ = SW / GW                                   # detector px -> source px
def grab(t, path=cut):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", path, "-frames:v", "1", "-vf",
                          f"scale={GW}:{GH}", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(GH, GW, 3)
FORCE = {round(float(a), 2): int(x) for a, x in spec.get("force_x", [])}   # [[shot_start_out, x], ...] by eye
FITH = int(round(BS * SHh / SW)); FITY = (BS - FITH) // 2      # wide "shared shot": whole frame across the square
def crop_x(faces):
    if not len(faces): return (SW - CS) // 2
    fs = sorted(faces, key=lambda f: -f[2] * f[3])
    big = fs[0]; keep = [f for f in fs if f[2] * f[3] >= 0.3 * big[2] * big[3]]
    x1 = min(f[0] for f in keep) * k_; x2 = max(f[0] + f[2] for f in keep) * k_
    if len(keep) >= 2 and (x2 - x1) > CS - 120: return -1          # both people can't fit a square: show the wide whole
    cx = (x1 + x2) / 2
    return int(np.clip(cx - CS / 2, 0, SW - CS))
shot_x = []
for t0, t1 in zip(cuts, cuts[1:]):
    faces = []
    for q in (0.3, 0.5, 0.7):
        _, f = det.detect(grab(t0 + (t1 - t0) * q))
        if f is not None: faces += [list(x[:4]) for x in f if x[3] >= 30]
    _fk = [k for k in FORCE if abs(k - t0) < 0.2]                     # nearest shot start (joins are frame-quantised)
    cx_ = FORCE[_fk[0]] if _fk else crop_x(faces)
    if cx_ == -1:
        fb = [BOX_Y + FITY + (f[1] + f[3]) * k_ * BS / SW for f in faces]
    else:
        sc_ = BS / CS
        fb = [BOX_Y + (f[1] + f[3]) * k_ * sc_ for f in faces
              if f[0] * k_ + f[2] * k_ > cx_ and f[0] * k_ < cx_ + CS
              and f[2] * f[3] >= 0.4 * max(g[2] * g[3] for g in faces)]
    shot_x.append((t0, t1, cx_, max(fb) if fb else 0))
json.dump([[float(v) for v in r] for r in shot_x], open(f"{work}/shots.json", "w"))
print("shots:", [(round(a, 2), x, int(fb)) for a, b, x, fb in shot_x])
_fit = sum(b - a for a, b, x, _ in shot_x if x == -1)
print(f"HOST-CHECK: {_fit:.1f}s of two-shot (fit) frames" + ("  <-- under 5 s: force_x the wides or count host close-ups" if _fit < 5 else ""))
def xat(t):
    t += 0.5 / FPS
    for a, b, x, _ in shot_x:
        if a <= t < b: return x
    return shot_x[-1][2]
CAP_MID = spec.get("cap_y", 1150)
CAP_MAX = BOX_Y + BS - 110
def capy(t):
    t += 0.5 / FPS
    for a, b, x, fb in shot_x:
        if a <= t < b: return int(min(CAP_MAX, max(CAP_MID, fb + 90)))
    return CAP_MID

# ---------------------------------------------------------------- 5. compose frames
_cum, _c = [], 0.0
for (a, b), dq in zip(EDL, DQ): _cum.append(_c); _c += dq
def o(ts):
    for (a, b), c, dq in zip(EDL, _cum, DQ):
        if a - 0.01 <= ts <= b + 0.01: return (c + min(ts - a, dq)) / SP
    raise SystemExit(f"anchor {ts} is not inside any piece")
def _rows(key): return [[o(s0), o(s1), SRC, bs, bx] for s0, s1, bs, bx in [(r + [None])[:4] for r in spec.get(key, [])]]
# stock b-roll (Mixkit, free commercial licence): [src_anchor0, src_anchor1, file, file_offset]
BRF = [[o(s0), o(s1), f, float(off), None] for s0, s1, f, off in spec.get("broll_files", [])]
BR = sorted(_rows("broll_src") + BRF); COV = _rows("cover_src"); VIS = BR + COV
for i in range(1, len(BR)): assert BR[i][0] - BR[i - 1][1] >= 1.0, "two b-rolls < 1 s apart"
for b0, b1, *_ in BR: assert b0 >= 3.0, "no b-roll in the first 3 s"
print("b-roll (out):", [(round(b0, 2), round(b1, 2)) for b0, b1, *_ in BR], "cover:", [(round(b0, 2), round(b1, 2)) for b0, b1, *_ in COV])
hook = render_hook(spec["hook"], spec.get("hook_max", 80))
base = Image.new("RGBA", (W, H), (0, 0, 0, 255))
base.alpha_composite(hook, ((W - hook.width) // 2, BOX_Y - hook.height + 8))
base = np.array(base.convert("RGB"))[:, :, ::-1].copy()
mask = Image.new("L", (BS, BS), 0); ImageDraw.Draw(mask).rounded_rectangle([0, 0, BS - 1, BS - 1], radius=RAD, fill=255)
MASK = (np.asarray(mask.resize((BS, BS))).astype(np.float32) / 255)[:, :, None]
NAME = render_name(); NT = spec.get("name_tag")
def reader(path, ss=None, dur_=None):
    a = ["ffmpeg", "-v", "error"]
    if ss is not None: a += ["-ss", f"{ss:.3f}"]
    a += ["-i", path]
    if dur_ is not None: a += ["-t", f"{dur_:.3f}"]
    a += ["-vf", f"fps={FPS:.4f},scale={SW}:{SHh}:force_original_aspect_ratio=increase,crop={SW}:{SHh}",
          "-f", "rawvideo", "-pix_fmt", "bgr24", "-"]
    return subprocess.Popen(a, stdout=subprocess.PIPE)
def blend(dst, rgba, x, y, op=1.0):
    h, w = rgba.shape[:2]
    x0, y0 = max(0, x), max(0, y); x1, y1 = min(dst.shape[1], x + w), min(dst.shape[0], y + h)
    if x1 <= x0 or y1 <= y0: return
    src = rgba[y0 - y:y1 - y, x0 - x:x1 - x]
    al = src[:, :, 3:4].astype(np.float32) / 255 * op
    dst[y0:y1, x0:x1] = (src[:, :, 2::-1] * al + dst[y0:y1, x0:x1] * (1 - al)).astype(np.uint8)

rd = reader(cut)
brd = {i: None for i in range(len(VIS))}
enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                        "-r", f"{FPS:.4f}", "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "17",
                        "-pix_fmt", "yuv420p", f"{work}/video.mp4"], stdin=subprocess.PIPE)
FS = SW * SHh * 3
canvas = base.copy()
for n in range(NF):
    t = n / FPS
    buf = rd.stdout.read(FS)
    if len(buf) < FS: break
    fr = np.frombuffer(buf, np.uint8).reshape(SHh, SW, 3)
    inb = None
    for i, br in enumerate(VIS):
        if br[0] <= t < br[1]:
            if brd[i] is None: brd[i] = reader(br[2], br[3], (br[1] - br[0]) * (SP if br[2] == SRC else 1) + 1)
            bb = brd[i].stdout.read(FS)
            if len(bb) == FS: fr = np.frombuffer(bb, np.uint8).reshape(SHh, SW, 3)
            inb = i; break
    x = xat(t) if inb is None else int(np.clip(VIS[inb][4] if VIS[inb][4] is not None else (SW - CS) // 2, 0, SW - CS))
    canvas = base.copy()
    if x == -1:
        bg = cv2.resize(fr[:, (SW - CS) // 2:(SW + CS) // 2], (BS // 8, BS // 8), interpolation=cv2.INTER_AREA)
        bg = cv2.resize(cv2.GaussianBlur(bg, (0, 0), 3), (BS, BS), interpolation=cv2.INTER_LINEAR).astype(np.float32) * 0.55
        bg[FITY:FITY + FITH] = cv2.resize(fr, (BS, FITH), interpolation=cv2.INTER_AREA)
        sq = bg
    else:
        sq = cv2.resize(fr[:, x:x + CS], (BS, BS), interpolation=cv2.INTER_LANCZOS4).astype(np.float32)
    reg = canvas[BOX_Y:BOX_Y + BS, BOX_X:BOX_X + BS].astype(np.float32)
    canvas[BOX_Y:BOX_Y + BS, BOX_X:BOX_X + BS] = (sq * MASK + reg * (1 - MASK)).astype(np.uint8)
    if NT and inb is None and NT[0] <= t < NT[1]:      # never over b-roll
        a_ = min(1.0, (t - NT[0]) / 0.15, (NT[1] - t) / 0.15)
        blend(canvas, NAME, BOX_X + 40, BOX_Y + BS - NAME.shape[0] - 40, a_)
    for t0, t1, ci, j in cap_events:
        if t0 <= t < t1:
            im = render_caption(ci, TOKS[ci], j)
            cy = capy(t) if inb is None else CAP_MID
            blend(canvas, im, (W - im.shape[1]) // 2, cy - im.shape[0] // 2)
            break
    enc.stdin.write(canvas.tobytes())
rd.kill()
for r in brd.values():
    if r: r.kill()

# ---- end card: "LIKE FOR MORE / insights" (0.75 s). The square blurs + darkens; title (and later the logo) stay sharp
OS = float(spec.get("outro_secs", 0.75)); NO = int(round(OS * FPS))
last = canvas.astype(np.float32); TOPC = BOX_Y - 10
blurred = cv2.GaussianBlur(last, (0, 0), 26)
gray = cv2.cvtColor(blurred.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32)[:, :, None]
dark = (blurred * 0.55 + gray * 0.45) * 0.42
cream, tan = (242, 235, 221), tuple(spec.get("outro_accent", [196, 164, 120]))
fb_ = ImageFont.truetype(f"{FONTS}/EBGaramond12-Bold.ttf", 92); fi = ImageFont.truetype(f"{FONTS}/EBGaramond12-Italic.ttf", 128)
CYo = BOX_Y + BS // 2
txt = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dt = ImageDraw.Draw(txt)
top = "LIKE FOR MORE"; ws = [dt.textlength(c, font=fb_) for c in top]; tw = sum(ws) + 12 * (len(top) - 1); xx = (W - tw) / 2
for c, w_ in zip(top, ws): dt.text((xx, CYo - 70), c, font=fb_, fill=cream + (255,), anchor="lm"); xx += w_ + 12
dt.text((W / 2, CYo + 55), "insights", font=fi, fill=tan + (255,), anchor="mm")
TXT = np.asarray(txt).astype(np.float32); sha = cv2.GaussianBlur(TXT[:, :, 3], (0, 0), 9) * 0.75
ss_ = lambda u: (lambda v: v * v * (3 - 2 * v))(min(1.0, max(0.0, u)))
for i in range(NO):
    t = i / FPS; kk = ss_(t / 0.10)
    fr2 = last.copy()
    fr2[TOPC:] = last[TOPC:] * (1 - kk) + dark[TOPC:] * kk
    a = ss_((t - 0.04) / 0.10)
    if a > 0:
        sa = (sha * a / 255.0)[:, :, None]; fr2 = fr2 * (1 - sa)
        ta = (TXT[:, :, 3:4] / 255.0) * a
        fr2 = fr2 * (1 - ta) + TXT[:, :, 2::-1] * ta
    r_ = ss_((t - 0.06) / 0.18)
    if r_ > 0:
        hw = int((max(tw, 420) / 2 + 40) * r_)
        for ry in (CYo - 145, CYo + 150):
            fr2[ry - 1:ry + 2, W // 2 - hw:W // 2 + hw] = np.array(tan[::-1], np.float32) * a + fr2[ry - 1:ry + 2, W // 2 - hw:W // 2 + hw] * (1 - a)
    enc.stdin.write(np.clip(fr2, 0, 255).astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait()
TOT = dur + NO / FPS

# ---------------------------------------------------------------- 6. audio: voice + bell + music bed (+4 dB on the card) + b-roll sfx
ain = ["-i", f"{work}/video.mp4", "-i", cut]
fl = [f"[1:a]apad=whole_dur={TOT:.3f}[v0]"]; mix = "[v0]"; k = 2
mus = spec.get("music")
if mus:
    ain += ["-stream_loop", "-1", "-i", mus]
    fl.append(f"[{k}:a]atrim=0:{TOT:.3f},asetpts=N/SR/TB,aformat=sample_rates=48000:channel_layouts=stereo,"
              f"loudnorm=I={spec.get('music_lufs', -31)}:TP=-6,volume='if(gt(t,{dur:.3f}),1.585,1)':eval=frame,"
              f"afade=t=in:d=0.05,afade=t=out:st={TOT-0.3:.3f}:d=0.3[m]"); mix += "[m]"; k += 1
sfx = [(0.0, spec.get("start_bing", "586"), spec.get("start_bing_vol", 0.6))] if spec.get("start_bing", "586") else []
for b0, b1, *_ in BR: sfx += [(b0 - 0.004, "click", 0.55), (b1 - 0.25, "swoosh", 0.40)]
for tt, f, v in sfx:
    ain += ["-i", f"/tmp/claude-0/v2/sfx/{f}.mp3"]
    fl.append(f"[{k}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={v},adelay={int(max(0, tt) * 1000)}:all=1[s{k}]"); mix += f"[s{k}]"; k += 1
fl.append(f"{mix}amix=inputs={mix.count('[')}:normalize=0:duration=first,atrim=0:{TOT:.3f}[a]")
mixwav = f"{work}/mix.wav"
cmd = ["ffmpeg", "-v", "error", "-y"] + ain + ["-filter_complex", ";".join(fl), "-map", "[a]",
       "-c:a", "pcm_s16le", "-ar", "48000", "-t", f"{TOT:.3f}", mixwav]
subprocess.run(cmd, check=True)

# ---------------------------------------------------------------- 7. logo + handle (mandatory, whole clip), one file per platform
LOGO = "/tmp/claude-0/v2/c4/dl_res/CTA_LOGO RAW LAW MEDIA/logo 2"
lg = Image.open(LOGO).convert("RGBA"); lg = lg.crop(lg.getbbox())
LW = spec.get("logo_w", 330); lg = lg.resize((LW, round(lg.height * LW / lg.width)), Image.LANCZOS)   # uniform scale: no distortion
OPA = spec.get("logo_opacity", 0.7)
for tag, handle in (("ig", "@rawlawmedia"), ("yt", "@raymakesmedia")):
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    LX, LY = 90, spec.get("logo_y", 300)
    ov.alpha_composite(lg, (LX, LY))
    fh = font(f"{FONTS}/Montserrat-ExtraBold.ttf", 34)
    ImageDraw.Draw(ov).text((LX + LW + 22, LY + lg.height / 2), handle, font=fh, anchor="lm", fill=(255, 255, 255, 255))
    a = np.asarray(ov).astype(np.float32); a[:, :, 3] *= OPA
    png = f"{work}/logo_{tag}.png"; Image.fromarray(a.astype(np.uint8)).save(png)
    o_ = OUT[:-4] + f"_{tag}.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", f"{work}/video.mp4", "-i", png, "-i", mixwav,
                    "-filter_complex", "[0:v][1:v]overlay=0:0[v]", "-map", "[v]", "-map", "2:a", "-t", f"{TOT:.3f}",
                    "-c:v", "libx264", "-crf", "18", "-preset", "fast", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", o_], check=True)
    print("done", o_, f"{TOT:.2f}s")
