"""v3 renderer: huge poppy captions (1-2 words, bouncing highlight boxes), bigger lower hook with drop-in,
B-roll as animated pop-in cards, emoji stickers with wiggle, punchline impacts (zoom punch, flash, shake, stamp),
sound effects. usage: python3 make3.py spec.json
"""
import bisect, json, math, re, subprocess, sys
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

sys.path.insert(0, str(Path(__file__).parent))
import editor as M

CODE = Path(__file__).parent
CAP_FONT = str(CODE / "assets" / "fonts" / "Montserrat-Black.ttf")
HOOK_FONT = str(CODE / "assets" / "fonts" / "Anton-Regular.ttf")
EMOJI = CODE / "assets" / "emoji"
SFX = CODE / "assets" / "sfx"
OW, OH, FPS = M.OW, M.OH, M.FPS
_bf_mask = None
_grade_lut = None
CAP_Y, CAP_Y_SPLIT = 1010, 960
CALM = True              # no shakes, no zoom creep, no caption bounce/tilt, no wobbling cards (user: 'too jittery')
TAG_T0, TAG_DUR = 0.45, 0.55   # name tag typewriter reveal
CAP_FLOOR = 1600          # lowest caption bottom edge (user: captions were drifting to the very bottom)
CAP_GOAL = 1080          # caption centre: just under the chin, nearer the middle of the screen
HOOK_TOP = 300
HOOK_CY = None            # None = hook at the top (user preference)
HOOK_TOP_Y = 180          # just below TikTok/Shorts top bar
HOOK_DROP = 430
PALETTE = [(34, 197, 94), (139, 92, 246), (249, 115, 22), (236, 72, 153), (14, 165, 233)]
YEL = (255, 230, 0)
THEME = {"accent": None, "cap_style": "box"}   # cap_style "ghost" (Dec 16): no box, thinner letters - for clips where captions must sit on the face
CAP_FONT_THIN = str(CODE / "assets" / "fonts" / "Montserrat-VF.ttf")            # set per spec: {"accent": [r,g,b]} -> brand colour theme
_f = {}


def font(path, size, wght=None):
    k = (path, size, wght)
    if k not in _f:
        _f[k] = ImageFont.truetype(path, size)
        if wght:
            _f[k].set_variation_by_axes([wght])
    return _f[k]


def emoji_img(key, size):
    return Image.open(EMOJI / f"{key}.png").convert("RGBA").resize((size, size), Image.LANCZOS)


def ease_back(u, over=1.6):
    """0..1 -> overshooting ease-out."""
    u = min(max(u, 0.0), 1.0) - 1
    return 1 + u * u * ((over + 1) * u + over)


def scale_img(im, s, rot=0.0):
    if s <= 0.01:
        return None
    out = im if abs(s - 1) < 0.005 else im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))),
                                                  Image.BILINEAR)
    if abs(rot) > 0.05:
        out = out.rotate(rot, resample=Image.BICUBIC, expand=True)
    return out


def fade(im, a):
    if a >= 0.999:
        return im
    im = im.copy()
    im.putalpha(im.getchannel("A").point(lambda v: int(v * max(0.0, a))))
    return im


def paste(frame, rgba, cx, cy):
    if rgba is None:
        return
    a = np.asarray(rgba)
    h, w = a.shape[:2]
    x0, y0 = int(cx - w / 2), int(cy - h / 2)
    x1, y1, x2, y2 = max(0, x0), max(0, y0), min(OW, x0 + w), min(OH, y0 + h)
    if x2 <= x1 or y2 <= y1:
        return
    sub = a[y1 - y0:y2 - y0, x1 - x0:x2 - x0].astype(np.float32)
    al = sub[..., 3:4] / 255.0
    roi = frame[y1:y2, x1:x2].astype(np.float32)
    frame[y1:y2, x1:x2] = (sub[..., :3][..., ::-1] * al + roi * (1 - al)).astype(np.uint8)


def shadowed(im, blur=10, off=(8, 12), strength=0.6):
    pad = blur * 3
    out = Image.new("RGBA", (im.width + pad * 2, im.height + pad * 2), (0, 0, 0, 0))
    sh = Image.new("RGBA", im.size, (0, 0, 0, 255))
    sh.putalpha(im.getchannel("A").point(lambda v: int(v * strength)))
    out.alpha_composite(sh, (pad + off[0], pad + off[1]))
    out = out.filter(ImageFilter.GaussianBlur(blur))
    out.alpha_composite(im, (pad, pad))
    return out


# ------------------------------------------------------------------ hook
_fdet = None


def off_face(cx, cy, w, h, fbs, lo, hi):
    """nudge an overlay centre vertically until its box clears every face (stays within lo..hi)"""
    for fx0, fy0, fx1, fy1 in fbs:
        if fx1 > cx - w / 2 and fx0 < cx + w / 2 and cy + h / 2 > fy0 and cy - h / 2 < fy1:
            below, above = fy1 + h / 2 + 10, fy0 - h / 2 - 10
            cy = below if below + h / 2 < hi else (above if above - h / 2 > lo else cy)
    return cy


def compose_fit(fr, shot, zf, dy=0):
    if zf >= 1.0 or shot["mode"] == "split":
        return M.compose(fr, shot, max(zf, 1.0) if shot["mode"] != "split" else zf)
    H, W = fr.shape[:2]
    cw_req = H * OW / OH / zf
    cw = min(W, cw_req)
    s_ = min(1.0, W / cw_req)                     # panel narrower than the pull-back wants: SHRINK it (keep aspect), never squash
    ow_ = int(round(OW * s_ / 2)) * 2
    sh = min(OH, int(round(ow_ * H / cw)))
    cx = min(max(shot["x"] * W, cw / 2), W - cw / 2)
    small = M.warp(fr, cx, H / 2, cw, H, ow_, sh)
    bgsrc = M.warp(fr, cx, H / 2, cw, H, OW, min(OH, int(round(OW * H / cw))))
    bg = cv2.resize(cv2.GaussianBlur(cv2.resize(bgsrc, (OW // 12, max(2, bgsrc.shape[0] // 12))), (0, 0), 2.0), (OW, OH))
    out = (bg * 0.5).astype(np.uint8)
    y0 = (OH - sh) // 3 + int(round(dy))           # dy: move the pulled-back panel down (split_fit: face top under the title)
    x0 = (OW - ow_) // 2
    a0, a1 = max(0, y0), min(OH, y0 + sh)
    out[a0:a1, x0:x0 + ow_] = small[a0 - y0:a1 - y0]
    return out


def opaque_rows(rgba):
    """first/last row with visible pixels (alpha > 24) of an RGBA overlay: transparent bounce/shadow margin is not text"""
    a = np.asarray(rgba)[..., 3] > 24
    r = np.where(a.any(1))[0]
    return (int(r[0]), int(r[-1])) if len(r) else (0, a.shape[0] - 1)


def face_boxes(img):
    """speaker faces in a 1080x1920 frame as (x0, y0, x1, y1), padded to include forehead and chin"""
    global _fdet
    if _fdet is None:
        _fdet = cv2.FaceDetectorYN.create(str(M.ASSETS / "models" / "face_detection_yunet_2023mar.onnx"), "", (270, 480), 0.6, 0.3, 50)
    _fdet.setInputSize((270, 480))
    d = _fdet.detect(cv2.resize(img, (270, 480)))[1]
    out = []
    for f in (d if d is not None else []):
        x, y, w, h = [float(v) * 4 for v in f[:4]]
        if w * h < 120 * 120:                      # tiny background face: ignore
            continue
        out.append((x - 0.10 * w, y - 0.08 * h, x + 1.10 * w, y + 1.05 * h))
    return out


def render_hook(lines, emoji=None, max_size=112):
    """each line gets its own (largest fitting) size so the block uses the full width."""
    imgs = []
    for i, (t, style) in enumerate(lines):
        e = emoji if (emoji and i == len(lines) - 1) else None
        size = max_size
        while size > 60:
            f = font(HOOK_FONT, size)
            cap_h = f.getbbox("HGQ")[3] - f.getbbox("HGQ")[1]
            if f.getlength(t) + 70 + (cap_h * 1.3 if e else 0) <= 1000:
                break
            size -= 2
        f = font(HOOK_FONT, size)
        top, bot = f.getbbox("HGQ")[1], f.getbbox("HGQ")[3]
        cap_h = bot - top
        pad_x, pad_y = 34, int(size * 0.15)
        tw = f.getlength(t)
        w = int(tw + 2 * pad_x + (cap_h * 1.3 if e else 0))
        h = cap_h + 2 * pad_y
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        A = THEME["accent"]
        styles = {"white": ((255, 255, 255, 255), (0, 0, 0)), "yellow": ((255, 230, 0, 255), (0, 0, 0)),
                  "red": ((235, 40, 40, 255), (255, 255, 255))}
        if A:
            styles.update({"accent": (tuple(A) + (255,), (0, 0, 0)), "black": ((12, 12, 12, 255), tuple(A)),
                           "yellow": (tuple(A) + (255,), (0, 0, 0)), "red": ((12, 12, 12, 255), tuple(A))})
        bg, fg = styles[style]
        d.rounded_rectangle([0, 0, w - 1, h - 1], radius=int(size * 0.2), fill=bg)
        d.text((pad_x, pad_y - top), t, font=f, fill=fg)
        if e:
            em = emoji_img(e, int(cap_h * 1.25))
            im.alpha_composite(em, (int(pad_x + tw + cap_h * 0.08), (h - em.height) // 2))
        imgs.append(im)
    gap = 14
    W = max(i.width for i in imgs)
    H = sum(i.height for i in imgs) + gap * (len(imgs) - 1)
    block = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    y = 0
    for im in imgs:
        block.alpha_composite(im, ((W - im.width) // 2, y))
        y += im.height + gap
    return shadowed(block).rotate(-2, resample=Image.BICUBIC, expand=True)


# ------------------------------------------------------------------ captions
def make_chunks(words, max_words=2, max_chars=12, gap=0.25):
    out, cur = [], []
    for w in words:
        if cur:
            n = sum(len(M.cap_text(x["w"])) + 1 for x in cur) + len(M.cap_text(w["w"]))
            if (len(cur) >= max_words or n > max_chars or w["s"] - cur[-1]["e"] > gap
                    or re.search(r"[.?!,]$", cur[-1]["w"])):
                out.append(cur)
                cur = []
        cur.append(w)
    if cur:
        out.append(cur)
    return out


_cc = {}


def render_caption(ci, toks, active, keywords, bounce):
    key = (ci, active, round(bounce, 2))
    if key in _cc:
        return _cc[key]
    if THEME.get("cap_style") == "ghost":
        return render_caption_ghost(ci, toks, active, keywords, bounce, key)
    base = 158
    f0 = font(CAP_FONT, base)
    total = sum(f0.getlength(t) for t in toks) + f0.getlength(" ") * (len(toks) - 1) + 60 * len(toks)
    size = int(base * min(1.0, 980 / total))
    f = font(CAP_FONT, size)
    fa = font(CAP_FONT, max(10, int(size * bounce)))
    col_box = tuple(THEME["accent"]) if THEME["accent"] else PALETTE[ci % len(PALETTE)]
    kw_col = tuple(THEME["accent"]) if THEME["accent"] else YEL
    space = f.getlength(" ")
    widths = [(fa if j == active else f).getlength(t) for j, t in enumerate(toks)]
    padx = int(size * 0.18)
    W = int(sum(widths) + space * (len(toks) - 1) + 2 * padx * len(toks) + 60)
    H = int(size * 1.9 * max(1.0, bounce))
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x = 30
    sw = max(8, int(size * 0.09))
    for j, (t, w) in enumerate(zip(toks, widths)):
        ff = fa if j == active else f
        cx = x + padx + w / 2
        if j == active:
            bb = d.textbbox((cx, H / 2), t, font=ff, anchor="mm")
            d.rounded_rectangle([bb[0] - padx, bb[1] - int(size * 0.16), bb[2] + padx, bb[3] + int(size * 0.16)],
                                radius=int(size * 0.22), fill=col_box + (255,))
            if THEME["accent"]:
                d.text((cx, H / 2), t, font=ff, anchor="mm", fill=(0, 0, 0))
            else:
                d.text((cx, H / 2), t, font=ff, anchor="mm", fill=(255, 255, 255), stroke_width=int(sw * 0.6),
                       stroke_fill=(0, 0, 0))
        else:
            plain = re.sub(r"[^A-Z0-9$]", "", t)
            d.text((cx, H / 2), t, font=ff, anchor="mm", fill=kw_col if plain in keywords else (255, 255, 255),
                   stroke_width=sw, stroke_fill=(0, 0, 0))
        x += w + space + 2 * padx
    out = shadowed(im, blur=8, off=(6, 10), strength=0.7)
    _cc[key] = out
    return out


def render_caption_ghost(ci, toks, active, keywords, bounce, key):
    """User Dec 16: when the footage can't fit big captions AND a clear face, drop the box and thin the letters
    for the WHOLE clip, so the face still shows through. Same size, Montserrat Bold (700), thin outline,
    active word in the accent colour (lifted for legibility)."""
    base = 158
    f0 = font(CAP_FONT_THIN, base, 700)
    total = sum(f0.getlength(t) for t in toks) + f0.getlength(" ") * (len(toks) - 1) + 40 * len(toks)
    size = int(base * min(1.0, 980 / total))
    f = font(CAP_FONT_THIN, size, 700)
    acc = tuple(THEME["accent"]) if THEME["accent"] else YEL
    acc = tuple(int(c + (255 - c) * 0.25) for c in acc)          # a touch lighter: reads on skin and on black
    space = f.getlength(" ")
    widths = [f.getlength(t) for t in toks]
    W = int(sum(widths) + space * (len(toks) - 1) + 80)
    H = int(size * 1.7)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x = 40
    sw = max(3, int(size * 0.03))
    for j, (t, w) in enumerate(zip(toks, widths)):
        plain = re.sub(r"[^A-Z0-9$]", "", t)
        col = acc if j == active else (255, 255, 255)          # one colour job: the word being said
        d.text((x + w / 2, H / 2), t, font=f, anchor="mm", fill=col, stroke_width=sw, stroke_fill=(0, 0, 0))
        x += w + space
    out = shadowed(im, blur=6, off=(3, 5), strength=0.55)
    _cc[key] = out
    return out


# ------------------------------------------------------------------ b-roll card
def card(frame_bgr, w=840, h=600, border=12, radius=44):
    img = M.cover(frame_bgr, w, h)
    im = Image.fromarray(img[..., ::-1]).convert("RGBA")
    mask = Image.new("L", (w, h), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, w - 1, h - 1], radius=radius, fill=255)
    im.putalpha(mask)
    framed = Image.new("RGBA", (w + 2 * border, h + 2 * border), (0, 0, 0, 0))
    ImageDraw.Draw(framed).rounded_rectangle([0, 0, framed.width - 1, framed.height - 1], radius=radius + border,
                                             fill=(255, 255, 255, 255))
    framed.alpha_composite(im, (border, border))
    return shadowed(framed, blur=14, off=(10, 16), strength=0.7)


def stamp(text, color):
    f = font(HOOK_FONT, 190)
    bb = f.getbbox(text)
    im = Image.new("RGBA", (bb[2] - bb[0] + 80, bb[3] - bb[1] + 80), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((40 - bb[0], 40 - bb[1]), text, font=f, fill=color, stroke_width=12,
                            stroke_fill=(0, 0, 0))
    return shadowed(im)


# ------------------------------------------------------------------ main
def main(spec_path):
    spec = json.load(open(spec_path))
    THEME["accent"] = spec.get("theme", {}).get("accent")
    THEME["cap_style"] = spec.get("cap_style", "box")
    _cc.clear()
    if spec.get("src"):
        M.SRC = spec["src"]
    global FPS                                           # render at the SOURCE frame rate: 24->30 duplicates every 4th frame (judder)
    _r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=avg_frame_rate",
                         "-of", "csv=p=0", M.SRC], capture_output=True, text=True).stdout.strip().split("/")
    _sf = float(_r[0]) / float(_r[1]) if len(_r) == 2 and float(_r[1]) else 30.0
    FPS = M.FPS = int(round(_sf)) if 23 <= _sf <= 31 else 30
    M.AN_FPS = FPS                                       # shot analysis on the source's own frames: cut times exact (no 1-frame wrong crop)
    if spec.get("sr"):                                   # AI super-resolution for low-res (720p) sources
        _orig_warp = getattr(M, "_orig_warp", M.warp)
        M._orig_warp = _orig_warp
        _sr = cv2.dnn_superres.DnnSuperResImpl_create()
        _sr.readModel(str(Path(__file__).parent / "sr" / "FSRCNN_x3.pb")); _sr.setModel("fsrcnn", 3)

        def warp_sr(fr, cx, cy, cw, ch, w, h):
            Hh, Ww = fr.shape[:2]
            cw, ch = min(cw, Ww), min(ch, Hh)
            if w / cw < 1.6:                              # little upscaling needed -> plain path
                return _orig_warp(fr, cx, cy, cw, ch, w, h)
            x0 = int(max(0, np.clip(cx - cw / 2, 0, Ww - cw) - 2)); y0 = int(max(0, np.clip(cy - ch / 2, 0, Hh - ch) - 2))
            x1 = int(min(Ww, x0 + cw + 5)); y1 = int(min(Hh, y0 + ch + 5))
            up = _sr.upsample(np.ascontiguousarray(fr[y0:y1, x0:x1]))
            b = cv2.GaussianBlur(up, (0, 0), 1.5); up = cv2.addWeighted(up, 1.5, b, -0.5, 0)
            return _orig_warp(up, (cx - x0) * 3, (cy - y0) * 3, cw * 3, ch * 3, w, h)
        M.warp = warp_sr
    name = spec["name"]
    wd = Path(spec_path).parent / f"build4_{name}"
    wd.mkdir(exist_ok=True)
    words = []
    for w in json.load(open(spec["words"])):
        if words and (w["w"].startswith(("-", ".", "%", ",")) and w["w"][:2] != ". ") and w["s"] - words[-1]["e"] < 0.6:
            words[-1] = dict(words[-1], w=words[-1]["w"] + w["w"], e=w["e"])
        else:
            words.append(w)
    if spec.get("edit") == "v3":
        import edl2
        edl, kept_v2 = edl2.build3(words, spec["segments"], FPS, spec.get("drop_at", []), pause=float(spec.get("pause", 0.5)), env=M._energy(), trust_aligner=spec.get("trust_aligner", False))
    elif spec.get("edit") == "v2":
        import edl2
        edl, kept_v2 = edl2.build(words, spec["segments"], M._energy(), FPS, spec.get("drop_at", []))
    else:
        edl, kept_v2 = M.build_edl(words, spec["segments"]), None
    if spec.get("edl"):                                 # hand-checked cut list (auditioned with audition.py)
        _e = spec["edl"]
        if spec.get("fix_edges", True):                 # never start/stop a piece while a word is still sounding
            import edl2
            _e, _ch = edl2.fix_edges(_e, M._energy(), reach=float(spec.get("fix_reach", 0.25)), locked=spec.get("lock_edges", []), words=words)
            print("  edges moved off speech:", _ch, flush=True)
        edl = [[a, a + max(1, round((b - a) * FPS)) / FPS] for a, b in _e]
        # captions = exactly the words heard inside the hand-picked pieces (aligner midpoint), nothing cut, nothing missing
        kept_v2 = [w for w in words if any(a <= (w["s"] + w["e"]) / 2 < b for a, b in edl)]
    mp = M.Map(edl)
    print(name, "pieces", len(edl), "duration", round(mp.total, 1), flush=True)
    if mp.total > spec.get("max_len", 31):
        raise SystemExit(f"too long: {mp.total:.1f}s")
    plan = []
    for a_, b_, *_ in sorted(spec["segments"]):                     # only scan the pieces we use
        plan += M.analyze(a_ - 0.3, b_ + 0.4)
    plan.sort(key=lambda p: p["t0"])
    # ONE framing per CAMERA (user: 'so jittery'): per-shot face x made the picture slide up to ~250 px sideways at every
    # cut. Shots of the same camera (similar face size + position) are grouped; each group gets its duration-weighted
    # median x/y/fh. A webcam source = one group = one framing for the whole clip.
    _sg = [p for p in plan if p.get("mode") == "single"]
    if _sg and spec.get("lock_x", True):
        _groups = []
        for p in sorted(_sg, key=lambda q: q["t0"]):
            for g in _groups:   # single-linkage: close to ANY shot already in the group (comparing to g[0] only split one camera in two)
                if any(abs(p["fh"] - r["fh"]) < float(spec.get("lock_dfh", 0.25)) * max(p["fh"], r["fh"]) and abs(p["x"] - r["x"]) < float(spec.get("lock_dx", 0.16)) and abs(p.get("y", 0.5) - r.get("y", 0.5)) < 0.15 for r in g):   # lock_dx/lock_dfh: tighter for multi-angle podcasts (Dec 15: one guest, 3 angles chained into one lock -> face cut off)
                    g.append(p)
                    break
            else:
                _groups.append([p])

        def _wmed(ps, k):
            xs = sorted((q.get(k, 0.5), q["t1"] - q["t0"]) for q in ps)
            half, acc = sum(d for _, d in xs) / 2, 0.0
            for v, d in xs:
                acc += d
                if acc >= half:
                    return v
            return xs[-1][0]
        for gi, g in enumerate(_groups):
            X, Y, F = _wmed(g, "x"), _wmed(g, "y"), _wmed(g, "fh")
            for p in g:
                p["x"], p["y"], p["fh"], p["cam"] = X, Y, F, gi
            print(f"  camera {gi}: {len(g)} shots locked x={X:.3f} y={Y:.3f} fh={F:.3f}", flush=True)
    # SNAP CUTS TO CAMERA SWITCHES: the podcast's own editors switch cameras on the same pauses we cut on, so a piece that
    # starts/ends a few frames away from their camera switch shows a 1-5 frame sliver of the other camera = stutter.
    # Move the piece edge onto the camera switch whenever that only trims/extends silence (never a word).
    cam_cuts = sorted(p_["t0"] for p_ in plan)
    _env = M._energy()
    _loud = float(np.percentile(np.concatenate([_env[int(a * 100):int(b * 100)] for a, b, *_ in edl]), 90))
    def _quiet(x0, x1):                                  # silent by the WORDS *and* by the AUDIO (word timings miss decays)
        if any(w["e"] > x0 + 0.01 and w["s"] < x1 - 0.01 for w in words):
            return False
        i0, i1 = int(x0 * 100), int(x1 * 100) + 1
        return i1 <= i0 or float(_env[i0:i1].max()) < _loud - 20
    moved = 0
    for k_, (a_, b_) in enumerate(edl):
        for c_ in cam_cuts:
            if a_ < c_ <= a_ + 0.22 and _quiet(a_, c_):            # sliver at the start: trim it
                a_ = c_; moved += 1; break
            if False and a_ - 0.22 <= c_ < a_ and _quiet(c_, a_):  # never EXTEND a piece: unaligned fillers ('you know') leak in
                a_ = c_; moved += 1; break
        for c_ in reversed(cam_cuts):
            if b_ - 0.22 <= c_ < b_ and _quiet(c_, b_):            # sliver at the end: trim it
                b_ = c_; moved += 1; break
            if False and b_ < c_ <= b_ + 0.22 and _quiet(b_, c_):  # never EXTEND a piece (same reason)
                b_ = c_; moved += 1; break
        edl[k_] = [a_, a_ + max(1, round((b_ - a_) * FPS)) / FPS]
    mp = M.Map(edl)
    print(f"  cut edges snapped to camera switches: {moved}", flush=True)
    cutp = wd / "cut.mp4"
    M.cut(edl, cutp)
    cutv = cutp                                          # Dec 16: sources that repeat frames (tribes: ~4/s) = constant stutter.
    if spec.get("dedupe", True):                         # Replace each repeated frame with an optical-flow in-between (same count/timing).
        import dedupe
        _jn, _acc = [], 0
        for a_, b_ in edl:
            _jn.append(_acc); _acc += max(1, int(round((b_ - a_) * FPS)))
        cutv = dedupe.smooth(cutp, wd / "cut_dd.mp4", joins=_jn[1:])

    ow = []
    for w in words:
        if (kept_v2 is not None and any(w is k for k in kept_v2)) or \
           (kept_v2 is None and any(s <= (w["s"] + w["e"]) / 2 < e for s, e in edl)):
            s = mp.out(w["s"])
            ow.append(dict(w, s=s, e=max(s + 0.08, mp.out(w["e"]))))
    for t, txt in spec.get("fixes", []):
        for w in ow:
            if ("s_ws" in w and abs(w["s_ws"] - t) < 0.04) or ("s_ws" not in w and abs(mp.out(t) - w["s"]) < 0.08):
                w["w"] = txt
    ow = sorted([w for w in ow if w["w"].strip()], key=lambda w: w["s"])
    chunks = make_chunks(ow)
    starts = [c[0]["s"] for c in chunks]
    keywords = {k.upper() for k in spec.get("keywords", [])}

    logo = None
    if spec.get("logo"):
        L = spec["logo"]
        li = Image.open(L["file"]).convert("RGBA")
        lw = int(L.get("width", 560))
        li = li.resize((lw, int(li.height * lw / li.width)), Image.LANCZOS)
        logo = (shadowed(li, blur=10, off=(4, 6), strength=0.85), L.get("cy", 1500))
        M.SPLIT_BOTTOM_OFFSET = 0.26          # keep the bottom speaker's face above the logo
    hl = spec["hook_lines"]
    if hl and isinstance(hl[0], list) and len(hl) == 1 and len(hl[0]) == 2 and hl[0][1] not in ("white", "yellow", "red"):
        hl = [[hl[0][0], "white"], [hl[0][1], "yellow"]]          # tolerate [["line 1", "line 2"]]
    hl = [[x, "white" if i == 0 else "yellow"] if isinstance(x, str) else x for i, x in enumerate(hl)]
    hook = render_hook([tuple(x) for x in hl], spec.get("hook_emoji"), int(spec.get("hook_max", 112)))
    hook_end = spec.get("hook_seconds", 9999.0)   # hook stays up the WHOLE clip: removing it at 3.6s caused the 4s retention cliff
    pops = [(mp.out(p["at"]), emoji_img(p["emoji"], 230)) for p in spec.get("emoji_pops", [])]
    punches = ([] if CALM else [(0.0, None)]) + [(mp.out(p["at"]), stamp(p["text"], tuple(p.get("color", THEME["accent"] or YEL))) if p.get("text") else None)
               for p in spec.get("punch", [])]

    brolls = []
    for b in spec.get("broll", []):
        t0, t1 = mp.out(b["from"]), mp.out(b["to"]) + float(b.get("pad_out", 0.0))   # pad_out: hold the b-roll a few frames past a cut (bad first frame after it)
        # Dec 10 (user: "transition to b-roll is still jittery"): an edge a few frames from a jump cut = TWO picture changes
        # (b-roll -> 1-6 frame sliver of the old piece -> jump). Snap each edge ONTO the nearby cut: one clean switch,
        # and the b-roll swallows the jump cut.
        if spec.get("broll_snap", True):
            _cuts = [o for o in mp.off[1:]]
            _c1 = [c for c in _cuts if t1 - 0.3 <= c <= t1 + 0.8 and c > t0 + 1.0]
            if _c1:
                _n = min(_c1, key=lambda c: abs(c - t1)); print(f"  b-roll exit snapped {t1:.2f} -> cut {_n:.2f}", flush=True); t1 = _n + 1.0 / FPS   # overlap 1 frame: no 1-frame sliver of the old piece
            _c0 = [c for c in _cuts if t0 - 0.8 <= c <= t0 + 0.3 and c < t1 - 1.0 and c >= spec.get("broll_min_t", 3.4)]
            if _c0:
                _n = min(_c0, key=lambda c: abs(c - t0)); print(f"  b-roll entry snapped {t0:.2f} -> cut {_n:.2f}", flush=True); t0 = _n - 1.0 / FPS   # overlap 1 frame: no 1-frame sliver of the new piece
        else:                                            # Dec 16 (user: "an in-between when changing frames"): even with snapping off,
            for c in mp.off[1:]:                          # a b-roll edge 1-3 frames off a piece join = a 1-3 frame sliver. Put it ON the join.
                if abs(t0 - c) <= 3.2 / FPS: t0 = c
                if abs(t1 - c) <= 3.2 / FPS: t1 = c
        if t0 < spec.get("broll_min_t", spec.get("hook_seconds", 3.6) + 0.4):   # never cover the opening (override per spec when a listener cutaway must be covered)
            print(f"  WARNING b-roll SKIPPED (starts at {t0:.2f}s < broll_min_t): {b['file']} -- set broll_min_t if it covers a cutaway", flush=True)
            continue
        t0, t1 = (round(t0 * FPS) - 0.25) / FPS, (round(t1 * FPS) - 0.25) / FPS   # on the frame grid: b0 <= i/FPS < b1 has no float ties
        cap = cv2.VideoCapture(b["file"])
        cap.set(cv2.CAP_PROP_POS_MSEC, b.get("offset", 1.0) * 1000)
        sfps = cap.get(cv2.CAP_PROP_FPS) or 30
        fr = []
        while len(fr) < int((t1 - t0) * sfps) + 2:
            ok, f = cap.read()
            if not ok:
                break
            fr.append(f)
        brolls.append((t0, t1, fr, sfps, b.get("style", "card")))

    # ---- audio: voice + ducked music + sfx
    tot = mp.total
    _bs = spec.get("broll_sfx")                          # e.g. {"in": "click", "out": "swoosh"}: mouse click ON the cut to b-roll,
    if _bs:                                              # swoosh peaking ON the cut back (user's reference shorts, Dec 6)
        _bsfx = [(b[0] - 0.004, _bs.get("in", "click"), float(_bs.get("in_vol", 0.55))) for b in brolls] + \
                [(b[1] - 0.6 * 0.42, _bs.get("out", "swoosh"), float(_bs.get("out_vol", 0.40))) for b in brolls]
    else:
        _bsfx = [(b[0] - 0.55, "1489", 0.45 if b[4] == "card" else 0.3) for k, b in enumerate(brolls)
                 if k == 0 or b[0] - brolls[k - 1][1] > 0.6]
    sfx = [(t, "2358", 0.30) for t, _ in pops] + _bsfx + \
          [(t - 0.5, "1143", 0.9 if t == 0 else 0.75) for t, _ in punches]
    if spec.get("sfx_style", "ref") == "ref":          # reference-style sound design (user's examples)
        _kw = {k.upper() for k in spec.get("keywords", [])}
        last = -9.0
        for chk in chunks:                               # bright tick (32 ms, ~4 kHz) when a KEY word lands
            for w in chk:
                if re.sub(r"[^A-Z0-9$%']", "", w["w"].upper()) in _kw and w["s"] - last >= 0.6 and w["s"] > 0.4:
                    sfx.append((w["s"] - 0.01, "2568", 0.42)); last = w["s"]
        if logo:                                         # name tag types itself in: typewriter ticks
            sfx += [(TAG_T0 + k * TAG_DUR / 8 - 0.107, "1125", 0.32) for k in range(8)]
        sfx.append((-0.30, "1489", 0.30))                # whoosh into the first frame (pairs with the blur-in)
    if spec.get("start_bing"):                           # "snap into place" hit on frame 1 (user-picked snapD = 1125 crack + 2182 thump): grabs the ear before the first word
        sfx.append((float(spec.get("start_bing_t", 0.0)), str(spec["start_bing"]), float(spec.get("start_bing_vol", 0.45))))
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", spec["music"], "-t", "120", "-ac", "1", "-ar", "8000",
                          "-f", "f32le", "-"], capture_output=True).stdout
    ma = np.frombuffer(raw, np.float32)
    env = np.sqrt(np.convolve(ma ** 2, np.ones(8000 * 6) / (8000 * 6), "valid"))[::800]
    mstart = spec.get("music_start", float(np.argmax(env) * 0.1))
    inputs = ["-i", str(cutp), "-ss", f"{mstart:.2f}", "-stream_loop", "-1", "-i", spec["music"]]
    # music: with an end card the bed is CONSTANT (no ducking -- ducking made it vanish under the last lines, user Dec 6)
    # and is rendered as ONE continuous stream covering clip + end card; the end-card part is written to OUT.tailmusic.wav
    # and comes up +4 dB there (outro.py). Without an end card the old ducked bed + fade-out is kept.
    has_outro = spec.get("outro") is not None
    osecs = float((spec.get("outro") or {}).get("secs", 0.75)) if has_outro else 0.0
    mlen = tot + osecs
    # Dec 19 (user: "blur out the N-word, I don't want that on my channel"): bleep = mute the word + 1 kHz tone, output times
    _bl = []
    for a_, b_ in spec.get("bleep", []):
        for (s_, e_), o_ in zip(mp.edl, mp.off):
            if a_ < e_ and b_ > s_:
                _bl.append((o_ + max(a_, s_) - s_, o_ + min(b_, e_) - s_))
    _mute = ("volume=enable='" + "+".join(f"between(t,{x:.3f},{y:.3f})" for x, y in _bl) + "':volume=0," if _bl else "")
    fc = [f"[0:a]{_mute}highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=2,"
          f"loudnorm=I=-14:TP=-1.5:LRA=9,aformat=sample_rates=48000,aformat=channel_layouts=stereo,asplit=2[v][sc]"]
    if has_outro:
        mdb = spec.get("music_const_db", -26)
        fc += [f"[1:a]aformat=sample_rates=48000,aformat=channel_layouts=stereo,atrim=0:{mlen:.3f},loudnorm=I={mdb}:TP=-6,"
               f"aformat=sample_rates=48000,asplit=2[m0][m1]",
               f"[m0]atrim=0:{tot:.3f}[md]",
               f"[m1]atrim=start={tot:.3f},asetpts=PTS-STARTPTS,volume='min(1.585,1+0.585*t/0.15)':eval=frame[mtail]",
               "[sc]anullsink"]
    else:
        fc += [f"[1:a]aformat=sample_rates=48000,aformat=channel_layouts=stereo,atrim=0:{tot:.3f},"
               f"loudnorm=I={spec.get('music_db', -25)}:TP=-6,afade=t=out:st={max(0, tot - 1.2):.3f}:d=1.2[mu]",
               f"[mu][sc]sidechaincompress=threshold=0.04:ratio={spec.get('duck_ratio', 4)}:attack=30:release=450[md]"]
    labs = ["[v]", "[md]"]
    for k, (t, sid, vol) in enumerate(sfx):
        inputs += ["-i", str(SFX / f"{sid}.mp3")]
        ms = max(0, int(t * 1000))
        trim = f"atrim=start={-t:.3f},asetpts=PTS-STARTPTS," if t < 0 else ""
        fc.append(f"[{k + 2}:a]{trim}aformat=sample_rates=48000,aformat=channel_layouts=stereo,volume={vol},adelay={ms}|{ms}[s{k}]")
        labs.append(f"[s{k}]")
    for k, (x, y) in enumerate(_bl):
        inputs += ["-f", "lavfi", "-i", f"sine=frequency=1000:sample_rate=48000:duration={y - x:.3f}"]
        ms = int(x * 1000)
        fc.append(f"[{2 + len(sfx) + k}:a]aformat=sample_rates=48000,aformat=channel_layouts=stereo,volume=0.22,"
                  f"afade=t=in:d=0.01,afade=t=out:st={max(0.0, y - x - 0.01):.3f}:d=0.01,adelay={ms}|{ms}[b{k}]")
        labs.append(f"[b{k}]")
    if _bl: print(f"  bleeped {len(_bl)} words", flush=True)
    fc.append(f"{''.join(labs)}amix=inputs={len(labs)}:normalize=0:duration=first,alimiter=limit=0.89[out]")
    mix = wd / "mix.m4a"
    json.dump({"mstart": float(mstart), "music": str(spec["music"]), "tot": float(tot)}, open(str(spec["out"]) + ".meta.json", "w"))
    extra = (["-map", "[mtail]", "-t", f"{osecs:.3f}", "-c:a", "pcm_s16le", str(spec["out"]) + ".tailmusic.wav"]
             if has_outro else [])
    M.run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(fc), "-map", "[out]",
           "-t", f"{tot:.3f}", "-c:a", "aac", "-b:a", "192k", mix, *extra])

    # ---- video
    info = json.loads(M.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries",
                             "stream=width,height", "-of", "json", cutp]))["streams"][0]
    W, H = info["width"], info["height"]
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(cutv), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
                           stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{OW}x{OH}",
                            "-r", str(FPS), "-i", "-", "-i", mix, "-c:v", "libx264", "-preset", "slow", "-crf", "14", "-tune", "film",
                            "-profile:v", "high", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest",   # NEVER -c copy (Dec 15 rule)
                            "-movflags", "+faststart", spec["out"]], stdin=subprocess.PIPE)
    i = 0
    prev_key, base_z, key_start, jumps = None, 1.0, 0.0, 0
    _cur_piece, _piece_t = None, 0.0
    _last = None
    _hold_frames, _held = set(), None
    if spec.get("edit") == "v3":
        keys_seq = []
        for fi in range(int(mp.total * FPS) + 1):
            ts_, pc_ = mp.src((fi + 0.25) / FPS)
            keys_seq.append((M.shot_at(plan, ts_)[0], pc_))
        run_start = 0
        for fi in range(1, len(keys_seq) + 1):
            if fi == len(keys_seq) or keys_seq[fi][0] != keys_seq[run_start][0]:
                if run_start > 0 and (fi - run_start) <= 3:            # 1-3 frame sliver of another angle (longer = real cut, never freeze)
                    _hold_frames.update(range(run_start, fi))
                run_start = fi
    _need_drop, _cap_target, _cap_ci = float(HOOK_DROP), None, -1
    _HT = float(spec.get("hook_top", HOOK_TOP_Y))           # title top edge (Dec 7: user wants everything a bit higher -> 150)
    hook_bottom = _HT + opaque_rows(hook)[1]          # bottom of the visible title box
    cap_hi = (logo[1] - np.asarray(logo[0]).shape[0] / 2 - 12) if logo else OH - 90     # captions stop above the brand logo
    _first = True
    _prev_base, _prev_fb0, _nf_run, _fit = None, [], 0, 1.0
    _layout, _cur_lay, _lay_cap_y = {}, None, None
    _spk_cap_y = None
    _spk_faces = []
    face_log = {"frames": 0, "face_frames": 0, "caption_on_face": [], "hook_on_face": [], "speaker_shot_no_face": []}
    _f0_pending = False
    _fzN = int(round(float(spec.get("freeze_open", 0.0)) * FPS))   # Dec 9: the source cuts to the speaker a beat AFTER his first word ->
    _dbg_frames = set(spec.get("debug_frames", []))
    _vth_prev, _vc_piece, _vc_si, _vc_shot, _vc_sw = None, None, None, None, None
    _fzq, _fz_still = [], None                                       # hold his first frame under that word (never open on the listener)
    while True:
        if _fzN and i == 0:
            _fzq = [dec.stdout.read(W * H * 3) for _ in range(_fzN + 1)]
            _fz_still = _fzq[-1]
        if _fzq:
            buf = _fzq.pop(0)
            if i < _fzN and len(_fz_still) == W * H * 3:
                buf = _fz_still
        else:
            buf = dec.stdout.read(W * H * 3)
        if len(buf) < W * H * 3:
            break
        t = i / FPS
        fr = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
        _tq = (max(t, _fzN / FPS) if i < _fzN else t) + 0.25 / FPS   # Dec 16: t ON a piece boundary (10.600) fell in the OLD piece by float error
        ts, piece = mp.src(_tq)                                         # -> first frame of every piece got the previous piece's crop
        # (ts keeps the +10 ms: never lands before the piece start)
        si, shot = M.shot_at(plan, ts)
        if piece != _cur_piece:                          # new piece of the edit: note when it started
            _cur_piece, _piece_t = piece, t
        if t - _piece_t < 0.12:                          # first frames of a piece: shot analysis lags a frame or two -
            si2, shot2 = M.shot_at(plan, ts + 0.12)      # use the camera that actually fills this piece (no 2-frame wrong framing)
            if si2 != si:
                si, shot = si2, shot2
        # Dec 16 (user: "a jump, an in-between when changing frames"): shot boundaries from analyze() can be a frame
        # off the real camera switch, so the first frame of a wide got the close-up's crop (a slice of table). Crops
        # now change only on a frame that VISIBLY cuts: a hard cut takes the shot just after it; a plan change with
        # no visible cut keeps the old framing (max 0.2 s) until the picture really changes.
        _th = cv2.cvtColor(cv2.resize(fr, (64, 36), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY).astype(np.int16)
        _vcut = _vth_prev is not None and float(np.abs(_th - _vth_prev).mean()) > 14.0
        _vth_prev = _th
        if piece != _vc_piece:
            _vc_piece, _vc_si, _vc_shot, _vc_sw = piece, si, shot, None   # piece start: handled by the rule above
        elif _vcut:
            _sn, _shn = M.shot_at(plan, ts + 0.1)
            if _sn != _vc_si:
                si, shot = _sn, _shn                                     # plan switched late: take the new shot now
            _vc_si, _vc_shot, _vc_sw = si, shot, None
        elif si != _vc_si:
            if _vc_sw is None:
                _vc_sw = t
            if t - _vc_sw < 0.2:
                si, shot = _vc_si, _vc_shot                              # plan switched early: hold the old framing
            else:
                _vc_si, _vc_shot, _vc_sw = si, shot, None
        else:
            _vc_sw = None
        if shot.get("mode") == "split" and spec.get("split_top") in ("left", "right"):   # the SPEAKER goes in the big top panel
            _a, _b = sorted([(shot["x1"], shot["y1"]), (shot["x2"], shot["y2"])])
            if spec["split_top"] == "right":
                _a, _b = _b, _a
            shot = dict(shot, x1=_a[0], y1=_a[1], x2=_b[0], y2=_b[1])
        if i in _dbg_frames:
            print(f"  DBG frame {i} t={t:.3f} ts={ts:.3f} piece={piece} si={si} cam={shot.get('cam')} mode={shot.get('mode')} prev_key={prev_key} base_z={base_z}", flush=True)
        # Dec 16 (user: "a jump, an in-between when changing frames"): the jump-cut punch-in was keyed on the SHOT INDEX,
        # which can flicker between two shots of the same camera in a piece's first frames -> the 6% zoom came on for
        # ONE frame and went off again. Now: the zoom is decided once per piece, by CAMERA; inside a piece it only
        # resets on a real camera switch that lasts (>= 0.25 s after the piece started).
        _cam = shot.get("cam") if (shot.get("mode") == "single" and shot.get("cam") is not None) else ("s", si)
        if prev_key is None or piece != prev_key[1]:
            if prev_key is not None and prev_key[0] == _cam:
                jumps += 1
                base_z = 1.0 if spec.get("edit") == "v3" else (1.06 if jumps % 2 else 1.0)
            else:
                base_z, jumps = 1.0, 0
            key_start = t
        elif _cam != prev_key[0] and t - key_start >= 0.25:
            base_z, jumps, key_start = 1.0, 0, t
        prev_key = (_cam, piece)
        # punch-in on impacts
        pz, shake = 0.0, (0, 0)
        for pt, _ in punches:
            if pt <= t < pt + 0.45:
                k = 1 - (t - pt) / 0.45
                pz = max(pz, 0.08 * k)
                shake = (0, 0) if CALM else (int(14 * k * math.sin(t * 90)), int(10 * k * math.cos(t * 77)))
        z = base_z + (0.0 if CALM else min(0.03, (t - key_start) * 0.006)) + (0.0 if CALM else pz)   # CALM: rock-steady frame
        hf = spec.get("hook_focus")                      # "left"/"right": while the hook is up, one big face, no split
        if hf and shot["mode"] == "split" and t < hook_end + 0.3:
            Hs = fr.shape[0]
            pr = sorted([(shot["x1"], shot["y1"]), (shot["x2"], shot["y2"])])[1 if hf == "right" else 0]
            ch_p = min(Hs * float(spec.get("focus_cap", 0.62)), shot["fh"] * Hs * 3.2)   # focus_cap < 0.62 = tighter guest crop on wide two-shots
            if spec.get("split_fit"):                    # Dec 21: frame the guest's half like a single camera: pulled back to split_fit,
                _sf = float(spec["split_fit"])           # face top locked under the title, caption under the chin (one layout per clip)
                _cwf = Hs * OW / OH / _sf / fr.shape[1] / 2 + float(spec.get("split_margin", 0.012))   # half crop width + divider margin
                _sh = {"mode": "single", "x": max(pr[0], 0.5 + _cwf) if hf == "right" else min(pr[0], 0.5 - _cwf), "y": pr[1]}   # crop never reaches the divider
                _src = fr
                if spec.get("split_half"):               # Dec 23: a pulled-back crop is WIDER than the guest's half -> it showed the divider and a
                    _m = float(spec.get("split_margin", 0.012))   # sliver of the host. Crop ONLY the guest's half; compose_fit shrinks the panel
                    _W = fr.shape[1]                     # to fit and fills the sides with a blur of the same half.
                    _a = int(_W * (0.5 + _m)) if hf == "right" else 0
                    _b = _W if hf == "right" else int(_W * (0.5 - _m))
                    _src = np.ascontiguousarray(fr[:, _a:_b])
                    _sh = {"mode": "single", "x": min(1.0, max(0.0, (pr[0] * _W - _a) / (_b - _a))), "y": pr[1]}
                if "splitfocus" not in _layout:
                    _fb = face_boxes(compose_fit(_src, _sh, _sf))
                    if _fb:
                        _dy = max(-400.0, min(760.0, hook_bottom + float(spec.get("head_gap", 8)) - min(b[1] for b in _fb)))
                        if spec.get("fill"): _dy = 0.0     # Dec 22 (Lutnick brief "full screen 9:16, no black bars"): never shift the picture
                        _layout["splitfocus"] = [_sf, _dy, max(b[3] for b in _fb), 0]   # same shape as a single-camera layout:
                        print(f"  split_fit layout @ {t:.2f}s: fit {_sf:.2f} drop {_dy:.0f} chin {_layout['splitfocus'][2] + _dy:.0f}", flush=True)
                img = compose_fit(_src, _sh, _sf)        # the shared drop step below moves it under the title
                if "splitfocus" in _layout:
                    _cur_lay = _layout["splitfocus"]
            else:
                img = M.compose(fr, {"mode": "single", "x": pr[0], "y": pr[1]}, max(1.002, Hs / (2.0 * ch_p)) * (1 + pz))
            if face_boxes(img):                          # Dec 15: at a camera switch the decoded frame can already be the NEXT camera
                _hf_prev = img.copy()                    # while the shot is still the two-shot -> crop lands on black. Hold the last good frame.
            else:
                try:
                    img = _hf_prev.copy()
                except NameError:
                    pass
        else:
            lk = ("clip", shot["mode"], shot.get("cam", 0))   # ONE framing per camera for the whole clip (user: jitter)
            img = compose_fit(fr, shot, (z * _layout[lk][0]) if (lk in _layout and shot["mode"] != "split") else (z if shot["mode"] != "split" else 1.0 + pz))
        # LAYOUT LOCKED PER SHOT (no per-frame re-framing = no wobble): pull back a little if needed so the face sits
        # just under the title and the caption fits right under the chin, nearer the centre
        lk = ("clip", shot["mode"], shot.get("cam", 0))
        fb0 = face_boxes(img)
        _br_on = any(b0 <= t < b1 for b0, b1, *_ in brolls)
        if _br_on or shot["mode"] == "split":             # Dec 21: the held frame is from BEFORE the b-roll / another camera ->
            _prev_base, _nf_run = None, 0                  # holding it on the b-roll fade-out showed a 1-frame sliver of the old shot
        if not _br_on and shot["mode"] != "split":
            if not fb0 and _prev_base is not None and _nf_run < 3:   # speaker vanishes for 1-3 frames (bad frame at a camera cut): hold
                img, fb0, _nf_run = _prev_base.copy(), _prev_fb0, _nf_run + 1
            elif fb0:
                _nf_run = 0
                _prev_base, _prev_fb0 = img.copy(), fb0
        if shot["mode"] != "split" and not _br_on and fb0:
            top_ = min(b[1] for b in fb0)
            if lk not in _layout:
                fh_ = max(b[3] - b[1] for b in fb0)
                f_ = max(float(spec.get("min_fit", 0.72)), min(1.0, (CAP_GOAL - 120 - (hook_bottom + 20)) / (fh_ / z)))   # webcam close-ups need min_fit ~0.55   # sized on the UNzoomed face: jump-cut punch-ins stay visible
                if spec.get("fit"):                             # ONE size for every camera in the clip (no box size change at camera switches)
                    f_ = float(spec["fit"])
                if spec.get("max_face_h"):                      # Dec 23 (user: "stop zooming in, it zooms in so much it's unwatchable"):
                    f_ = max(float(spec.get("min_fit", 0.5)), min(1.0, float(spec["max_face_h"]) / (fh_ / z)))   # the source's tight close-up cams are pulled back to the medium cams' face size
                if f_ < 0.995 or (spec.get("fill") and f_ > 1.005):   # re-frame once (fill: zoom IN only, the frame stays covered), then measure again
                    img = compose_fit(fr, shot, z * f_)
                    fb0 = face_boxes(img) or fb0
                    top_ = min(b[1] for b in fb0)
                _layout[lk] = [f_, max(-400.0, min(760.0, hook_bottom + float(spec.get("head_gap", 8)) - top_)), max(b[3] for b in fb0), 0]
                if spec.get("fill"):                            # fill: no drop (the drop pads the gap with a dark blur = a black bar);
                    _layout[lk][1] = 0.0                        # the compact hook sits over the hair instead, like the brief's examples
                print(f'  layout {lk} @ {t:.2f}s: fit {f_:.2f} drop {_layout[lk][1]:.0f} face top {top_:.0f} bottom {_layout[lk][2]:.0f} hook_bottom {hook_bottom} cap_hi {cap_hi:.0f}', flush=True)
            else:                                               # safety: only if he leans under the title for 6+ frames
                L_ = _layout[lk]
                L_[3] = L_[3] + 1 if top_ + L_[1] < hook_bottom - 40 else 0
                if False and L_[3] >= 6:                                  # re-frame target; GLIDE there (a 1-frame snap reads as a glitch)
                    L_.append(max(-400.0, min(760.0, hook_bottom + 20 - top_))) if len(L_) < 5 else L_.__setitem__(4, max(-400.0, min(760.0, hook_bottom + 20 - top_)))
                    L_[3] = 0
                    print(f"  re-frame under title @ {t:.2f}s -> {L_[4]:.0f}", flush=True)
                if len(L_) >= 5 and abs(L_[4] - L_[1]) > 1:
                    L_[1] += (L_[4] - L_[1]) * 0.2
            _cur_lay = _layout[lk]
        if _cur_lay is not None:
            _need_drop = _cur_lay[1]
            _lay_cap_y = min(cap_hi - 110, _cur_lay[2] + _cur_lay[1] + float(spec.get("chin_off", -30)))   # chin_off: webcam -30, studio cams ~+75   # caption top TOUCHES the chin (face box bottom sits ~80px below the real chin)
        _first = False
        hk_k = 1.0
        if t < hook_end + 0.45:
            hk_k = 0.0 if t < hook_end else min(1.0, (t - hook_end) / 0.45)
            hk_k = hk_k * hk_k * (3 - 2 * hk_k)
            drop = int(_need_drop * (1 - hk_k))
            if spec.get("edit") == "v3" and t >= hook_end:
                full_img = img.copy()
                drop = HOOK_DROP if t < hook_end + 0.3 else 0
            if drop < 0:                                                # face sits low: lift the shot up (bottom is under the logo)
                u_ = -drop
                low = cv2.resize(cv2.GaussianBlur(cv2.resize(img[-OH // 6:], (OW // 16, 16)), (0, 0), 2.0), (OW, u_))
                img = np.vstack([img[u_:], (low * 0.5).astype(np.uint8)])
            if drop > 0:
                strip = img[:OH // 9]                                   # scenery above the head only
                small = cv2.resize(strip, (OW // 16, 12), interpolation=cv2.INTER_AREA)
                bg = cv2.resize(cv2.GaussianBlur(small, (0, 0), 2.0), (OW, OH // 2), interpolation=cv2.INTER_CUBIC)
                bg = (bg * 0.5).astype(np.uint8)
                out_ = np.empty_like(img)
                out_[:drop] = cv2.resize(bg, (OW, drop))
                out_[drop:] = img[:OH - drop]
                img = out_
                if spec.get("edit") == "v3" and t >= hook_end:
                    a_ = min(1.0, (t - hook_end) / 0.3)
                    img = cv2.addWeighted(full_img, a_, img, 1 - a_, 0)
        bf = int(spec.get("bottom_fade", 420))             # hide set branding / sponsor logos on the desk at the bottom edge
        if bf:
            global _bf_mask
            if _bf_mask is None or _bf_mask.shape[0] != bf:
                _bf_mask = (np.clip(np.linspace(0, 1.15, bf), 0, 1) ** 1.4)[:, None, None].astype(np.float32)
            img[-bf:] = (img[-bf:].astype(np.float32) * (1 - 0.92 * _bf_mask)).astype(np.uint8)
        if shake != (0, 0):
            img = np.roll(img, shake, axis=(0, 1))
        # (no opening zoom/blur: frame 1 must be sharp and stable - a push-in caused a 1-frame layout jump)
        if spec.get("grade"):                            # colour grade the speaker footage: dark/flat sets lose the swipe
            global _grade_lut
            _gc, _gb, _gg, _gs = spec["grade"]
            if _grade_lut is None:
                _grade_lut = np.clip(((np.arange(256) / 255.0) ** _gg * 255 * _gc - 128 * (_gc - 1) + _gb), 0, 255).astype(np.uint8)
            img = cv2.LUT(img, _grade_lut)
            if abs(_gs - 1) > 0.01:
                _hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
                _hsv[..., 1] = cv2.convertScaleAbs(_hsv[..., 1], alpha=_gs)
                img = cv2.cvtColor(_hsv, cv2.COLOR_HSV2BGR)
        if spec.get("edit") == "v3":
            if prev_key is not None and t - key_start < 3 / FPS and _held is not None and i not in _hold_frames:
                global _fdet
                if _fdet is None:
                    _fdet = cv2.FaceDetectorYN.create(str(M.ASSETS / "models" / "face_detection_yunet_2023mar.onnx"), "", (270, 480), 0.6, 0.3, 50)
                _sm = cv2.resize(img, (270, 480))
                if _fdet.detect(_sm)[1] is None:          # mid-dissolve / empty frame: keep the last good picture
                    _hold_frames.add(i)
            if i in _hold_frames and _held is not None:
                img = _held.copy()
            else:
                _held = img.copy()
        img = np.ascontiguousarray(M.sharpen(img))
        _intro = spec.get("intro")                    # Dec 9 (user): speaker SWIPES in over black with motion blur, done in <0.3 s,
        if _intro and t < float(_intro.get("dur", 0.26)):   # paired with the quick-swoosh start sfx; voice runs from frame 0
            _D = float(_intro.get("dur", 0.26)); _u = t / _D
            _x0 = float(_intro.get("start", 1.0))            # Dec 10 (user): never a black first frame -> start 0.5 = already halfway in
            _dx = int(round(OW * _x0 * (1 - _u) ** 3))
            _sg = 1 if _intro.get("from", "right") == "right" else -1
            if _intro.get("bg", "black") == "blur":          # blurred, darkened copy of the same shot behind him
                _bg = cv2.resize(img, (OW // 8, OH // 8), interpolation=cv2.INTER_AREA)
                _bg = cv2.GaussianBlur(_bg, (0, 0), 3)
                _bg = (cv2.resize(_bg, (OW, OH), interpolation=cv2.INTER_LINEAR) * 0.55).astype(np.uint8)
                _sh = _bg.copy()
            else:
                _sh = np.zeros_like(img)
            if _dx < OW:
                if _sg > 0:
                    _sh[:, _dx:] = img[:, :OW - _dx]
                else:
                    _sh[:, :OW - _dx] = img[:, _dx:]
            _k = int(min(float(_intro.get("blur_max", 181)), 0.5 * 3 * OW * _x0 * (1 - _u) ** 2 / _D / FPS)) | 1   # blur length ~ half the per-frame travel
            _sh = cv2.blur(_sh, (_k, 1)) if _k > 2 else _sh
            _rgb = int(_intro.get("rgb", 0) * (1 - _u) ** 2)   # RGB split while moving (snaps to 0 on landing)
            if _rgb > 0:
                _sh = _sh.copy()
                _sh[:, :, 2] = np.roll(_sh[:, :, 2], _rgb * _sg, axis=1)
                _sh[:, :, 0] = np.roll(_sh[:, :, 0], -_rgb * _sg, axis=1)
            img = np.ascontiguousarray(_sh)
        if _intro and _intro.get("flash") and float(_intro.get("dur", 0.26)) <= t < float(_intro.get("dur", 0.26)) + 0.13:
            _a = float(_intro["flash"]) * (1 - (t - float(_intro.get("dur", 0.26))) / 0.13) ** 2   # landing flash: "snaps" him in
            img = cv2.addWeighted(img, 1 - _a, np.full_like(img, 255), _a, 0)
        for pt, _ in punches:                        # white flash
            if pt > 0 and pt <= t < pt + 0.1:
                a = 0.55 * (1 - (t - pt) / 0.1)
                img = cv2.addWeighted(img, 1 - a, np.full_like(img, 255), a, 0)

        # b-roll cards
        for t0, t1, bfr, bfps, style in brolls:
            if t0 <= t < t1 and bfr and style == "full":
                # full-screen cutaway: snap-zoom in, slow push, quick out
                fb = bfr[min(len(bfr) - 1, int((t - t0) * bfps + 1e-3))]   # +1e-3: float error made floor() flip (frames 7,7,9 = b-roll judder, Dec 7)
                u = (t - t0) / 0.14
                zz = ((1.25 - 0.25 * ease_back(u, 1.2)) if u < 1 else 1.0 + 0.06 * (t - t0) / max(0.1, t1 - t0)) if spec.get("broll_zoom", False) else 1.0   # NO zoom by default (user: no zooms/punch-ins)
                full = M.cover(fb, OW, OH, zz)
                # click/swoosh style = HARD cuts both ways (Dec 7: the sideways smear + 80 ms crossfade read as jitter)
                a = 1.0 if (spec.get("broll_sfx") or spec.get("broll_hard")) else min(1.0, (t1 - t) / 0.08)   # broll_hard (Dec 21): the fade frame showed the speaker frame without its layout (1 zoomed frame)
                img = full if a >= 1 else cv2.addWeighted(full, a, img, 1 - a, 0)
                img = np.ascontiguousarray(img)
                continue
            if t0 <= t < t1 and bfr:
                c = card(bfr[min(len(bfr) - 1, int((t - t0) * bfps + 1e-3))])
                u_in, u_out = (t - t0) / 0.28, (t1 - t) / 0.2
                s = ease_back(u_in) if u_in < 1 else (0.9 + 0.1 * max(0.0, u_out) if u_out < 1 else 1.0)   # exit: slight shrink + FADE (no tiny box left on the face)
                rot = 0.0 if CALM else -4 + 2 * math.sin((t - t0) * 2.2) + (1 - min(1, u_in)) * -10
                ci = scale_img(c, s, rot)
                if ci is not None and u_in >= 1 and u_out < 1:
                    ci = ci.copy(); ci.putalpha(ci.getchannel("A").point(lambda v, k=max(0.0, u_out): int(v * k)))
                paste(img, ci, OW / 2, max(560, hook_bottom + np.asarray(c).shape[0] / 2 + 25) + (0 if CALM else 10 * math.sin((t - t0) * 3)))   # below the title

        fbs = face_boxes(img)
        _br_on = any(b0 <= t < b1 for b0, b1, *_ in brolls)      # faces inside stock footage are not the speaker
        _br_full = any(b0 <= t < b1 and st_ == "full" for b0, b1, _f, _p, st_ in brolls)
        _cap_faces = [] if _br_full else (_spk_faces if _br_on else fbs)   # captions dodge the SPEAKER only (b-roll faces may be covered)
        if not _br_on:
            _spk_faces = fbs
        face_log["frames"] += 1
        if not _br_on and not fb0:
            face_log["speaker_shot_no_face"].append(round(t, 3))
        if fbs and not _br_on:
            face_log["face_frames"] += 1
            if t < hook_end and min(b[1] for b in fbs) < hook_bottom - 5:
                face_log["hook_on_face"].append(round(t, 2))
        # captions (exactly one chunk at a time)
        ci = bisect.bisect_right(starts, t) - 1
        if ci >= 0:
            chk = chunks[ci]
            end = min(chunks[ci + 1][0]["s"] if ci + 1 < len(chunks) else 1e9, chk[-1]["e"] + 0.5)
            if t < end:
                active = max([j for j, w in enumerate(chk) if w["s"] <= t + 0.02] or [0])
                since = t - chk[active]["s"]
                bounce = 1.0 if CALM else (1.0 + 0.22 * max(0.0, 1 - since / 0.13) if since >= 0 else 1.0)
                im = render_caption(ci, [M.cap_text(w["w"]) for w in chk], active, keywords,
                                    round(bounce * 20) / 20)
                s = (0.94 + 0.06 * min(1.0, (t - chk[0]["s"]) / 0.08)) if CALM else 0.72 + 0.28 * ease_back((t - chk[0]["s"]) / 0.1, 2.0)
                rot = 0.0 if CALM else (-3 if ci % 2 else 3) * (1 - min(1, (t - chk[0]["s"]) / 0.2)) + (-1.5 if ci % 2 else 1.5)
                cy = CAP_Y_SPLIT if shot["mode"] == "split" else (_lay_cap_y or CAP_Y)
                # NEVER on a face: per caption chunk, move it below the chin (or above the head) if it would cover one
                _r0, _r1 = opaque_rows(im)
                h2 = max(im.height / 2 - _r0, _r1 - im.height / 2) * max(1.0, s) + 10   # visible text only
                cx0, cx1 = OW / 2 - im.width / 2, OW / 2 + im.width / 2
                _hit = _cap_target is not None and any(fx1 > cx0 and fx0 < cx1 and _cap_target + h2 > fy0 and _cap_target - h2 < fy1
                                                        for fx0, fy0, fx1, fy1 in _cap_faces)
                if not _br_on and shot["mode"] != "split" and _lay_cap_y is not None:
                    _spk_cap_y = float(_lay_cap_y)               # Dec 10: remember the SPEAKER's caption height
                if hf and shot["mode"] == "split" and t < hook_end + 0.3 and not _br_full:   # Dec 15: guest-only crop of a split shot -> fixed height under the chin (it fell back to ABOVE the face)
                    _sfl = _layout.get("splitfocus")
                    _sfc = min(cap_hi - 110, _sfl[2] + _sfl[1] + float(spec.get("chin_off", -30))) if _sfl else None
                    _cap_ci, _cap_target, _hit = ci, float(spec.get("split_cap_y", _spk_cap_y or _sfc or 1330)), False
                    if _sfc and _spk_cap_y is None:
                        _spk_cap_y = float(_sfc)                 # b-roll right after a split-only opening keeps this height (it jumped to 960)
                    s, rot = 1.0, 0.0
                elif _br_full and _spk_cap_y is not None and spec.get("fixed_caps", True):
                    _cap_ci, _cap_target, _hit = ci, _spk_cap_y, False   # b-roll over a wide/host shot used THAT shot's layout -> caption jumped ~300px
                    s, rot = 1.0, 0.0
                elif shot["mode"] != "split" and _lay_cap_y is not None and spec.get("fixed_caps", True) and not _br_full:
                    _cap_ci, _cap_target, _hit = ci, float(_lay_cap_y), False   # ONE caption height for the whole clip: no jumping
                    s, rot = 1.0, 0.0                                            # no grow-in either
                elif ci != _cap_ci or _hit:                      # new caption, OR the face moved/came back (b-roll ended): re-place now
                    _cap_ci, _cap_target = ci, float(cy)
                    _floor = min(cap_hi, CAP_FLOOR)            # never down at the very bottom of the screen
                    for fx0, fy0, fx1, fy1 in _cap_faces:
                        if fx1 > cx0 and fx0 < cx1 and _cap_target + h2 > fy0 and _cap_target - h2 < fy1:
                            below, above = fy1 + h2 - 75, fy0 - h2 - 10   # detector box ends ~80px under the chin: this makes the caption TOUCH the chin
                            if below + h2 < _floor:
                                _cap_target = below
                            elif above - h2 > hook_bottom + 10:
                                _cap_target = above
                            else:
                                _cap_target = _floor - h2
                cy = _cap_target
                paste(img, scale_img(im, max(0.3, s), rot), OW / 2, cy)
                # log = text intruding into the real face (brows to chin, the detector box without safety padding)
                _near_edge = any(abs(t - b0) < 0.2 or abs(t - b1) < 0.2 for b0, b1, *_ in brolls)   # Dec 10: stale/stock-footage face boxes on the b-roll cut frames = false alarms that pushed captions down
                if not _near_edge and any(fx1 - (fx1 - fx0) / 12 > cx0 and fx0 + (fx1 - fx0) / 12 < cx1 and cy + h2 - 10 > fy0 + (fy1 - fy0) * 0.08 / 1.13
                       and cy - h2 + 10 < fy0 + (fy1 - fy0) * 1.08 / 1.13 for fx0, fy0, fx1, fy1 in _cap_faces):
                    face_log["caption_on_face"].append(round(t, 2))
                for fx0, fy0, fx1, fy1 in ([] if _near_edge else _cap_faces):   # how far the text reaches UP into the chin (user Dec 7: never, not even the chin)
                    if fx1 - (fx1 - fx0) / 12 > cx0 and fx0 + (fx1 - fx0) / 12 < cx1:
                        _intr = fy0 + (fy1 - fy0) * 1.08 / 1.13 - (cy - h2 + 10)
                        if _intr > face_log.get("max_chin_intrusion_px", -999) and cy - h2 + 10 > fy0 + (fy1 - fy0) * 0.5:
                            face_log["max_chin_intrusion_px"] = round(float(_intr), 1)

        # emoji stickers
        for pt, em in pops:
            if pt <= t < pt + 1.4:
                u = (t - pt) / 0.3
                s = ease_back(u, 2.2) * (1 - max(0, (t - pt - 1.2) / 0.2))
                rot = 12 * math.sin((t - pt) * 9) * math.exp(-(t - pt) * 1.5)
                cy = (CAP_Y_SPLIT if shot["mode"] == "split" else CAP_Y) - 250 + float(spec.get("emoji_dy", 0)) - 30 * min(1, (t - pt))   # emoji_dy ~820 = under the captions, never on the face
                paste(img, scale_img(em, max(0.05, s), rot), OW / 2 + 260, cy)
        # punch stamps
        for pt, st in punches:
            if st is not None and pt <= t < pt + 1.1:
                s = 1.6 - 0.6 * ease_back((t - pt) / 0.18, 1.2)
                a = 1 - max(0, (t - pt - 0.9) / 0.2)
                paste(img, fade(scale_img(st, s, 6), a), OW / 2, 1240 if logo else 1290)
        # hook: drop in with bounce, pop out
        if t < hook_end + 0.2:
            if t < hook_end:
                yoff = 0
                hk = scale_img(hook, 1.0 + 0.10 * max(0.0, 1 - t / 0.15))
            else:
                k = (t - hook_end) / 0.2
                yoff, hk = 0, fade(scale_img(hook, 1 + 0.25 * k), 1 - k)
            if hk is not None:
                cy_h = HOOK_CY if HOOK_CY else _HT + hook.height / 2
                paste(img, hk, OW / 2, cy_h + yoff)
        if logo and t >= TAG_T0:                      # brand/name tag: types itself in, then stays on top every frame
            if t < TAG_T0 + TAG_DUR:
                la = np.asarray(logo[0]).copy()
                cut_ = int(la.shape[1] * (t - TAG_T0) / TAG_DUR)
                la[:, cut_:, 3] = 0
                paste(img, Image.fromarray(la), OW / 2, logo[1])
            else:
                paste(img, logo[0], OW / 2, logo[1])
        # v3: soften same-camera jump cuts with a 3-frame blend from the last frame before the cut
        if spec.get("edit") == "v3":
            if False and prev_key is not None and jumps and not spec.get("jump_zoom") and key_start <= t < key_start + 3 / FPS and _last is not None:
                k = (t - key_start) * FPS
                a_ = [0.6, 0.3, 0.1][min(2, int(round(k)))]
                img = cv2.addWeighted(_last, a_, img, 1 - a_, 0)
            _last = img.copy() if t >= key_start + 2 / FPS or _last is None else _last
        if i == 0:
            _first_out = img.copy()
        LOOP = float(spec.get("loop", 0.0 if spec.get("outro") is not None else 0.45))   # seamless loop dissolve (off when an outro tail follows)
        if LOOP > 0 and t > tot - LOOP and i > 0:
            a_ = min(1.0, (t - (tot - LOOP)) / LOOP)
            a_ = a_ * a_ * (3 - 2 * a_)
            img = cv2.addWeighted(_first_out, a_, img, 1 - a_, 0)
        if i == 0 and not spec.get("intro"):             # frame 0 = copy of frame 1 (layout settles on frame 1; no first-frame jump)
            i += 1
            _f0_pending = True
            continue
        if _f0_pending:
            enc.stdin.write(img.tobytes())
            _f0_pending = False
        enc.stdin.write(img.tobytes())
        i += 1
    dec.wait()
    enc.stdin.close()
    enc.wait()
    sp = float(spec.get("speed", 1.0))
    if abs(sp - 1.0) > 0.001:                       # natural-pitch speed-up of the finished clip
        tmp_out = str(spec["out"]) + ".speed.mp4"
        M.run(["ffmpeg", "-y", "-v", "error", "-i", spec["out"], "-filter_complex",
               f"[0:v]setpts=PTS/{sp}[v];[0:a]atempo={sp}[a]", "-map", "[v]", "-map", "[a]", "-r", f"{FPS * sp:.3f}",  # keep every frame (no drop/dup)
               "-c:v", "libx264", "-preset", "slow", "-crf", "14", "-tune", "film", "-pix_fmt", "yuv420p",
               "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", tmp_out])
        Path(tmp_out).replace(spec["out"])
    json.dump([[float(a), float(b)] for a, b, *_ in edl], open(str(spec["out"]) + ".edl.json", "w"))   # final cut list (for the cut-edge check)
    face_log["broll_windows"] = [[round(b[0], 3), round(b[1], 3)] for b in brolls]   # render_clear ignores detector noise on b-roll edge frames
    json.dump(face_log, open(str(spec["out"]) + ".faces.json", "w"))
    print(f"   face visible {face_log['face_frames']}/{face_log['frames']} frames | caption on face: {len(face_log['caption_on_face'])} | hook on face: {len(face_log['hook_on_face'])}", flush=True)
    if spec.get("outro") is not None:                         # calm end card AFTER the last word (never over the clip)
        subprocess.run([sys.executable, str(Path(__file__).parent / "outro.py"), str(spec_path)], check=True)
    print("done", spec["out"], round(i / FPS / sp, 1), "s", flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
