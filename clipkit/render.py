"""Renderer: turns a clip spec (JSON) into a finished 1080x1920 clip. usage: python3 render.py spec.json"""
import bisect, json, math, re, subprocess, sys
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

sys.path.insert(0, str(Path(__file__).parent))
import editor as M

CODE = Path(__file__).resolve().parent
ASSETS = CODE / "assets"
CAP_FONT = str(ASSETS / "fonts" / "Montserrat-Black.ttf")
HOOK_FONT = str(ASSETS / "fonts" / "Anton-Regular.ttf")
EMOJI = ASSETS / "emoji"
SFX = ASSETS / "sfx"
OW, OH, FPS = M.OW, M.OH, M.FPS
_bf_mask = None
CAP_Y, CAP_Y_SPLIT = 1010, 960
CALM = True              # no shakes, no zoom creep, no caption bounce/tilt, no wobbling cards (user: 'too jittery')
TAG_T0, TAG_DUR = 0.45, 0.55   # name tag typewriter reveal
CAP_GOAL = 1300          # caption centre: just under the chin, nearer the middle of the screen
HOOK_TOP = 300
HOOK_CY = None            # None = hook at the top (user preference)
HOOK_TOP_Y = 255          # just below TikTok/Shorts top bar
HOOK_DROP = 430
PALETTE = [(34, 197, 94), (139, 92, 246), (249, 115, 22), (236, 72, 153), (14, 165, 233)]
YEL = (255, 230, 0)
CAP_SCALE = 0.68
THEME = {"accent": None}            # set per spec: {"accent": [r,g,b]} -> brand colour theme
# LOOKS: change the visual identity batch to batch (same template every upload reads as spam to YouTube).
# hook: font, per-line (box colour, text colour), corner radius, tilt. captions: font, highlight mode
#   "box" = active word in a coloured box, "color" = active word recoloured (no box); palette, keyword colour, stroke.
_F = lambda n: str(ASSETS / "fonts" / n)
LOOKS = {
    "classic": dict(hook_font="Anton-Regular.ttf", hook=[((255, 255, 255), (0, 0, 0)), ((235, 40, 40), (255, 255, 255))],
                    radius=0.2, tilt=-2, cap_font="Montserrat-Black.ttf", mode="box",
                    palette=[(34, 197, 94), (139, 92, 246), (249, 115, 22), (236, 72, 153), (14, 165, 233)],
                    kw=(255, 230, 0), text=(255, 255, 255), stroke=(0, 0, 0)),
    "money":   dict(hook_font="Oswald[wght].ttf", hook=[((14, 14, 14), (255, 255, 255)), ((22, 199, 132), (6, 30, 18))],
                    radius=0.12, tilt=0, cap_font="Poppins-Black.ttf", mode="box", palette=[(22, 199, 132)],
                    kw=(120, 255, 170), text=(255, 255, 255), stroke=(0, 0, 0)),
    "neon":    dict(hook_font="BebasNeue-Regular.ttf", hook=[((10, 10, 18), (0, 229, 255)), ((0, 229, 255), (10, 10, 18))],
                    radius=0.08, tilt=0, cap_font="ArchivoBlack-Regular.ttf", mode="color", palette=[(0, 229, 255)],
                    kw=(255, 70, 200), text=(255, 255, 255), stroke=(0, 0, 0)),
    "comic":   dict(hook_font="Bangers-Regular.ttf", hook=[((255, 214, 0), (20, 20, 20)), ((20, 20, 20), (255, 214, 0))],
                    radius=0.25, tilt=1.5, cap_font="Poppins-ExtraBold.ttf", mode="box", palette=[(255, 120, 30), (255, 214, 0)],
                    kw=(255, 214, 0), text=(255, 255, 255), stroke=(0, 0, 0)),
    "bold":    dict(hook_font="LilitaOne-Regular.ttf", hook=[((255, 255, 255), (90, 40, 200)), ((90, 40, 200), (255, 255, 255))],
                    radius=0.35, tilt=0, cap_font="Montserrat-ExtraBold.ttf", mode="color", palette=[(170, 120, 255)],
                    kw=(255, 220, 90), text=(255, 255, 255), stroke=(20, 10, 40)),
}
LOOK = dict(LOOKS["classic"])
_f = {}


def font(path, size):
    k = (path, size)
    if k not in _f:
        _f[k] = ImageFont.truetype(path, size)
        if "[wght]" in path:                                 # variable font: use its heaviest weight
            try:
                ax = _f[k].get_variation_axes()[0]
                _f[k].set_variation_by_axes([ax["maximum"]])
            except Exception:
                pass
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


def compose_fit(fr, shot, zf):
    if zf >= 1.0 or shot["mode"] == "split":
        return M.compose(fr, shot, max(zf, 1.0) if shot["mode"] != "split" else zf)
    H, W = fr.shape[:2]
    cw = min(W, H * OW / OH / zf)
    sh = int(round(OH * (cw * OH / OW) / H)) if cw < W else int(round(OW * H / W))
    sh = min(OH, int(round(OH * zf)))
    cx = min(max(shot["x"] * W, cw / 2), W - cw / 2)
    small = M.warp(fr, cx, H / 2, cw, H, OW, sh)
    bg = cv2.resize(cv2.GaussianBlur(cv2.resize(small, (OW // 12, sh // 12)), (0, 0), 2.0), (OW, OH))
    out = (bg * 0.5).astype(np.uint8)
    y0 = (OH - sh) // 3
    out[y0:y0 + sh] = small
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
        while size > 40:                                  # wide fonts + long titles: keep shrinking so it never runs off-screen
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
        if LOOK.get("_set"):                                  # look: colours by line position
            bg_, fg_ = LOOK["hook"][min(i, len(LOOK["hook"]) - 1)]
            style = "_look"
        styles = {"white": ((255, 255, 255, 255), (0, 0, 0)), "yellow": ((255, 230, 0, 255), (0, 0, 0)),
                  "red": ((235, 40, 40, 255), (255, 255, 255))}
        if A:
            styles.update({"accent": (tuple(A) + (255,), (0, 0, 0)), "black": ((12, 12, 12, 255), tuple(A)),
                           "yellow": (tuple(A) + (255,), (0, 0, 0)), "red": ((12, 12, 12, 255), tuple(A))})
        bg, fg = (tuple(bg_) + (255,), tuple(fg_)) if style == "_look" else styles[style]
        if LOOK.get("hook_outline"):                        # brand briefs: big white text, black outline, no box
            sw = max(4, int(size * 0.10))
            d.text((pad_x, pad_y - top), t, font=f, fill=(255, 255, 255, 255), stroke_width=sw, stroke_fill=(0, 0, 0, 255))
        else:
            d.rounded_rectangle([0, 0, w - 1, h - 1], radius=int(size * LOOK.get("radius", 0.2)), fill=bg)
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
    tilt = LOOK.get("tilt", -2)
    return shadowed(block).rotate(tilt, resample=Image.BICUBIC, expand=True) if tilt else shadowed(block)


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
    base = int(158 * CAP_SCALE)                          # user (Dec 3): captions were too big/thick -> default 0.68
    f0 = font(CAP_FONT, base)
    total = sum(f0.getlength(t) for t in toks) + f0.getlength(" ") * (len(toks) - 1) + 60 * len(toks)
    size = int(base * min(1.0, (980 * CAP_SCALE + 120) / total))
    f = font(CAP_FONT, size)
    fa = font(CAP_FONT, max(10, int(size * bounce)))
    pal = LOOK["palette"] if LOOK.get("_set") else PALETTE
    col_box = tuple(THEME["accent"]) if THEME["accent"] else tuple(pal[ci % len(pal)])
    kw_col = tuple(THEME["accent"]) if THEME["accent"] else tuple(LOOK["kw"] if LOOK.get("_set") else YEL)
    txt, stk = tuple(LOOK.get("text", (255, 255, 255))), tuple(LOOK.get("stroke", (0, 0, 0)))
    space = f.getlength(" ")
    widths = [(fa if j == active else f).getlength(t) for j, t in enumerate(toks)]
    padx = int(size * 0.18)
    W = int(sum(widths) + space * (len(toks) - 1) + 2 * padx * len(toks) + 60)
    H = int(size * 1.9 * max(1.0, bounce))
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    x = 30
    sw = max(4, int(size * 0.065))
    for j, (t, w) in enumerate(zip(toks, widths)):
        ff = fa if j == active else f
        cx = x + padx + w / 2
        if j == active and LOOK.get("_set") and LOOK.get("mode") == "color":   # recolour the spoken word, no box
            d.text((cx, H / 2), t, font=ff, anchor="mm", fill=col_box, stroke_width=sw, stroke_fill=stk)
        elif j == active:
            bb = d.textbbox((cx, H / 2), t, font=ff, anchor="mm")
            d.rounded_rectangle([bb[0] - padx, bb[1] - int(size * 0.16), bb[2] + padx, bb[3] + int(size * 0.16)],
                                radius=int(size * 0.22), fill=col_box + (255,))
            if THEME["accent"]:
                d.text((cx, H / 2), t, font=ff, anchor="mm", fill=(0, 0, 0))
            else:
                d.text((cx, H / 2), t, font=ff, anchor="mm", fill=txt, stroke_width=int(sw * 0.6), stroke_fill=stk)
        else:
            plain = re.sub(r"[^A-Z0-9$]", "", t)
            d.text((cx, H / 2), t, font=ff, anchor="mm", fill=kw_col if plain in keywords else txt,
                   stroke_width=sw, stroke_fill=stk)
        x += w + space + 2 * padx
    out = shadowed(im, blur=8, off=(6, 10), strength=0.7)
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
    if bb[2] - bb[0] > 860:                              # long stamps shrink to fit the width (they were cut off at the sides)
        f = font(HOOK_FONT, int(190 * 860 / (bb[2] - bb[0])))
        bb = f.getbbox(text)
    im = Image.new("RGBA", (bb[2] - bb[0] + 80, bb[3] - bb[1] + 80), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((40 - bb[0], 40 - bb[1]), text, font=f, fill=color, stroke_width=12,
                            stroke_fill=(0, 0, 0))
    return shadowed(im)


def compose_wide(fr, x, top, zoom=1.0, center=True):
    """VLOG "fit" layout: the whole landscape frame (optionally zoomed, centred on x) across the full width,
    sitting under the title over a blurred, darkened copy of itself. Returns (image, bottom edge of the video)."""
    H, W = fr.shape[:2]
    cw = W / max(1.0, zoom)
    vh = int(round(OW * H / cw))
    vh = min(vh, OH - top - 260)                       # always leave room for captions below
    if center:
        top = max(top, int((top + OH - 300) / 2 - vh / 2))  # centred in the space between title and captions
    ch = vh * cw / OW
    bg = M.cover(cv2.resize(fr, (W // 8, H // 8)), OW // 8, OH // 8)
    bg = cv2.resize(cv2.GaussianBlur(bg, (0, 0), 6), (OW, OH))
    out = (bg * 0.42).astype(np.uint8)
    vid = M.warp(fr, x * W, H / 2, cw, ch, OW, vh)
    out[top:top + vh] = vid
    return out, top + vh


def compose_side(fr, panels, top, ph, zoom=1.0, gap=8):
    """TIER-BOARD shows: facecams cut out of the board graphic and set side by side across the full width (speaker
    first, the reactor next to them) - faces big instead of thumbnails. panels = [[x0, y0, x1, y1], ...] fractions."""
    H, W = fr.shape[:2]
    bg = M.cover(cv2.resize(fr, (W // 8, H // 8)), OW // 8, OH // 8)
    out = (cv2.resize(cv2.GaussianBlur(bg, (0, 0), 6), (OW, OH)) * 0.42).astype(np.uint8)
    n = len(panels); pw = (OW - gap * (n - 1)) // n
    for i, (x0, y0, x1, y1) in enumerate(panels):
        cx, cy = (x0 + x1) / 2 * W, (y0 + y1) / 2 * H
        cw, ch = (x1 - x0) * W, (y1 - y0) * H
        if cw / ch > pw / ph:
            cw = ch * pw / ph
        else:
            ch = cw * ph / pw
        cw, ch = cw / max(1.0, zoom), ch / max(1.0, zoom)
        out[top:top + ph, i * (pw + gap):i * (pw + gap) + pw] = M.warp(fr, cx, cy, cw, ch, pw, ph)
    return out, top + ph


def compose_stack(fr, panels, top, gap=0):
    """STREAM layout: crop panels out of the stream frame (facecam, gameplay, guest cam ...), each scaled to the full
    1080 width and stacked from `top` down over a blurred fill. panels = [[x0, y0, x1, y1], ...] as fractions of the
    source frame. Returns (image, y of the seam under the FIRST panel) - captions sit there, between the panels."""
    H, W = fr.shape[:2]
    bg = M.cover(cv2.resize(fr, (W // 8, H // 8)), OW // 8, OH // 8)
    out = (cv2.resize(cv2.GaussianBlur(bg, (0, 0), 6), (OW, OH)) * 0.42).astype(np.uint8)
    y, seam = top, None
    for x0, y0, x1, y1 in panels:
        cw, ch = (x1 - x0) * W, (y1 - y0) * H
        ph = min(int(round(OW * ch / cw)), OH - y)
        if ph <= 0:
            break
        out[y:y + ph] = M.warp(fr, (x0 + x1) / 2 * W, (y0 + y1) / 2 * H, cw, ch * ph / round(OW * ch / cw), OW, ph)
        y += ph + gap
        seam = y - gap if seam is None else seam
    return out, seam


_peaks = {}


def sfx_peak(sid, reverse=False):
    """time (s) of a sound effect's loudest moment (after reversing, if asked) - used to land a hit on a frame"""
    k = (sid, reverse)
    if k not in _peaks:
        a = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(SFX / f"{sid}.mp3"), "-ac", "1", "-ar", "8000",
                                          "-f", "s16le", "-"], capture_output=True).stdout, np.int16).astype(np.float32)
        if reverse:
            a = a[::-1]
        e = np.sqrt(np.convolve(a ** 2, np.ones(400) / 400, "same"))
        _peaks[k] = float(np.argmax(e) / 8000) if len(e) else 0.0
    return _peaks[k]


def glitch_fx(img, k, seed):
    """digital glitch: RGB split + displaced horizontal slices + scanline noise. k = strength 0..1"""
    rng = np.random.default_rng(seed)
    out = img.copy()
    sh = int(6 + 26 * k)
    out[..., 2] = np.roll(img[..., 2], sh, axis=1)            # red right
    out[..., 0] = np.roll(img[..., 0], -sh, axis=1)           # blue left
    for _ in range(int(3 + 9 * k)):
        y0 = int(rng.integers(0, OH - 40)); h = int(rng.integers(12, int(40 + 160 * k)))
        out[y0:y0 + h] = np.roll(out[y0:y0 + h], int(rng.integers(-1, 2) * rng.integers(20, int(40 + 140 * k))), axis=1)
    if k > 0.4:
        out[::4] = (out[::4] * 0.7).astype(np.uint8)
    return out


def compose_inset(fr, top, bottom=40):
    """INSET layout for vertical sources with their own burned-in captions: the WHOLE frame, scaled to fit under the
    title, over a blurred darkened copy of itself (nothing cropped, nothing covered)."""
    H, W = fr.shape[:2]
    bh = OH - top - bottom
    bw = int(round(bh * W / H))
    if bw > OW - 30:
        bw = OW - 30; bh = int(round(bw * H / W))
    bg = cv2.resize(cv2.GaussianBlur(cv2.resize(M.cover(fr, OW // 8, OH // 8), (OW // 8, OH // 8)), (0, 0), 5), (OW, OH))
    out = (bg * 0.45).astype(np.uint8)
    x0 = (OW - bw) // 2
    out[top:top + bh, x0:x0 + bw] = cv2.resize(fr, (bw, bh), interpolation=cv2.INTER_AREA)
    return out, top + bh


def badge(text, dot=True):
    f = font(HOOK_FONT, 62)
    t0, t1 = f.getbbox("HGQ")[1], f.getbbox("HGQ")[3]
    padx, pady, dot_r = 30, 14, 14
    w = int(f.getlength(text) + 2 * padx + 3 * dot_r)
    h = int(t1 - t0 + 2 * pady)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=16, fill=(235, 40, 40, 255))
    if dot:
        d.ellipse([padx - 4, h / 2 - dot_r, padx - 4 + 2 * dot_r, h / 2 + dot_r], fill=(255, 255, 255, 255))
    d.text((padx + 3 * dot_r, pady - t0), text, font=f, fill=(255, 255, 255))
    return shadowed(im, blur=6, off=(4, 6), strength=0.6)


# ------------------------------------------------------------------ main
def main(spec_path):
    spec = json.load(open(spec_path))
    def res(p):
        q = Path(p)
        return str(q if q.is_absolute() or q.exists() else ASSETS / q)
    global CALM
    CALM = bool(spec.get("calm", True))
    RAW = spec.get("edit") == "raw"                      # vlog / action mode
    MOVIE = spec.get("layout") == "movie"                # films: whole frame big in the middle, blurred fill, no hard crop
    INSET = spec.get("layout") == "inset"                # vertical source with burned-in captions: whole frame under the title
    global HOOK_TOP_Y
    HOOK_TOP_Y = int(spec.get("hook_top", 220 if MOVIE else 255))
    if spec.get("music"):
        spec["music"] = res(spec["music"])
    for b in spec.get("broll", []):
        b["file"] = res(b["file"])
    if spec.get("logo"):
        spec["logo"]["file"] = res(spec["logo"]["file"])
    THEME["accent"] = spec.get("theme", {}).get("accent")
    global CAP_SCALE
    CAP_SCALE = float(spec.get("cap_scale", 0.68))
    global HOOK_FONT, CAP_FONT                           # per-batch look: {"look": "money"} or {"look": {...overrides}}
    lk_ = spec.get("look")
    LOOK.clear(); LOOK.update(LOOKS["classic"])
    if lk_:
        base_ = LOOKS[lk_] if isinstance(lk_, str) else dict(LOOKS[lk_.get("base", "classic")], **lk_)
        LOOK.update(base_); LOOK["_set"] = True
    HOOK_FONT, CAP_FONT = _F(LOOK["hook_font"]), _F(LOOK["cap_font"])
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
        _sr.readModel(str(ASSETS / "sr" / "FSRCNN_x3.pb")); _sr.setModel("fsrcnn", 3)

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
    wd = Path(spec.get("work_dir", Path(spec_path).parent)) / f"build_{name}"
    wd.mkdir(exist_ok=True)
    words = []
    for w in (json.load(open(spec["words"])) if spec.get("words") else []):   # a moment can have no speech at all
        if words and (w["w"].startswith(("-", ".", "%")) and w["w"][:2] != ". ") and w["s"] - words[-1]["e"] < 0.6:
            words[-1] = dict(words[-1], w=words[-1]["w"] + w["w"], e=w["e"])
        else:
            words.append(w)
    if RAW:
        import edl2
        edl, kept_v2 = edl2.build_raw(words, spec["segments"], FPS, env=M._energy(),
                                      trim_dead=float(spec.get("trim_dead", 0)), motion=M.motion)
    elif spec.get("edit") == "v3":
        import edl2
        edl, kept_v2 = edl2.build3(words, spec["segments"], FPS, spec.get("drop_at", []), env=M._energy(), trust_aligner=spec.get("trust_aligner", False))
    elif spec.get("edit") == "v2":
        import edl2
        edl, kept_v2 = edl2.build(words, spec["segments"], M._energy(), FPS, spec.get("drop_at", []))
    else:
        edl, kept_v2 = M.build_edl(words, spec["segments"]), None
    if spec.get("edl"):                                 # hand-checked cut list (auditioned with audition.py)
        edl = [[a, a + max(1, round((b - a) * FPS)) / FPS] for a, b in spec["edl"]]
        # captions = exactly the words heard inside the hand-picked pieces (aligner midpoint), nothing cut, nothing missing
        kept_v2 = [w for w in words if any(a <= (w["s"] + w["e"]) / 2 < b for a, b in edl)]
    mp = M.Map(edl)
    print(name, "pieces", len(edl), "duration", round(mp.total, 1), flush=True)
    plan = []
    for a_, b_, *_ in sorted(spec["segments"]):                     # only scan the pieces we use
        plan += M.analyze(a_ - 0.3, b_ + 0.4)
    plan.sort(key=lambda p: p["t0"])
    # SNAP CUTS TO CAMERA SWITCHES: the podcast's own editors switch cameras on the same pauses we cut on, so a piece that
    # starts/ends a few frames away from their camera switch shows a 1-5 frame sliver of the other camera = stutter.
    # Move the piece edge onto the camera switch whenever that only trims/extends silence (never a word).
    cam_cuts = sorted(p_["t0"] for p_ in plan)
    def _quiet(x0, x1):
        return not any(w["e"] > x0 + 0.01 and w["s"] < x1 - 0.01 for w in words)
    moved = 0
    exact_t = [x[0] for x in spec["segments"] if len(x) > 2 and x[2] == "exact"] + \
              [x[1] for x in spec["segments"] if len(x) > 2 and x[2] == "exact"]
    for k_, (a_, b_) in enumerate(edl):
        if any(abs(a_ - x) < 0.02 or abs(b_ - x) < 0.02 for x in exact_t):
            continue                                               # hand-placed frame-exact edge: leave it alone
        for c_ in cam_cuts:
            if a_ < c_ <= a_ + 0.22 and _quiet(a_, c_):            # sliver at the start: trim it
                a_ = c_; moved += 1; break
            if a_ - 0.22 <= c_ < a_ and _quiet(c_, a_):            # switch just before: start on it
                a_ = c_; moved += 1; break
        for c_ in reversed(cam_cuts):
            if b_ - 0.22 <= c_ < b_ and _quiet(c_, b_):            # sliver at the end: trim it
                b_ = c_; moved += 1; break
            if b_ < c_ <= b_ + 0.22 and _quiet(b_, c_):            # switch just after: run to it
                b_ = c_; moved += 1; break
        edl[k_] = [a_, a_ + max(1, round((b_ - a_) * FPS)) / FPS]
    print(f"  cut edges snapped to camera switches: {moved}", flush=True)
    # INSTANT REPLAY: the crazy moment again in slow motion, inserted right after it happens (or at "at")
    fx = [None] * len(edl)
    for r in spec.get("replay", []):
        ra, rb = float(r["from"]), float(r["to"])
        at, sp_ = float(r.get("at", rb)), float(r.get("speed", 0.5))
        k = next((k for k, (a_, b_) in enumerate(edl) if a_ - 1e-3 <= at <= b_ + 0.25), None)
        if k is None:
            print(f"  WARNING replay at {at:.2f} is not inside the edit - skipped", flush=True)
            continue
        a_, b_ = edl[k]
        rpiece = [ra, ra + max(1, round((rb - ra) / sp_ * FPS)) / FPS * sp_]
        rfx = {"speed": sp_, "audio": r.get("audio", "deep"), "interp": r.get("interp", "blend"),
               "zoom": float(r.get("zoom", 1.15)), "label": r.get("label", "REPLAY")}
        cut_at = a_ + round((min(at, b_) - a_) * FPS) / FPS
        if cut_at - a_ < 2 / FPS or b_ - cut_at < 2 / FPS:     # at a piece edge: just insert after it
            edl.insert(k + 1, rpiece); fx.insert(k + 1, rfx)
        else:
            edl[k:k + 1] = [[a_, cut_at], rpiece, [cut_at, b_]]
            fx[k:k + 1] = [fx[k], rfx, fx[k]]
    mp = M.Map(edl, [f["speed"] if f else 1.0 for f in fx])
    max_len = spec.get("max_len", 60 if RAW else 31)
    if mp.total > max_len:
        raise SystemExit(f"too long: {mp.total:.1f}s (max_len {max_len})")
    cutp = wd / "cut.mp4"
    M.cut(edl, cutp, fx)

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
    chunks = make_chunks(ow) if spec.get("captions", True) else []   # off when the source already has captions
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
    hl = spec.get("hook_lines") or []
    if hl and isinstance(hl[0], list) and len(hl) == 1 and len(hl[0]) == 2 and hl[0][1] not in ("white", "yellow", "red"):
        hl = [[hl[0][0], "white"], [hl[0][1], "yellow"]]          # tolerate [["line 1", "line 2"]]
    hl = [[x, "white" if i == 0 else "yellow"] if isinstance(x, str) else x for i, x in enumerate(hl)]
    hook = render_hook([tuple(x) for x in hl], spec.get("hook_emoji"), int(spec.get("hook_size", 112))) if hl else None
    hook_end = spec.get("hook_seconds", 9999.0)   # hook stays up the WHOLE clip: removing it at 3.6s caused the 4s retention cliff
    _at = lambda p: float(p["at_out"]) if "at_out" in p else mp.out(p["at"])   # output time, or source time mapped
    pops = [(_at(p), emoji_img(p["emoji"], 230)) for p in spec.get("emoji_pops", [])]
    punch_fx = {round(_at(p), 3) for p in spec.get("punch", []) if p.get("fx")}   # zoom+shake even when CALM
    punches = ([] if CALM else [(0.0, None)]) + [(_at(p), stamp(p["text"], tuple(p.get("color", THEME["accent"] or YEL))) if p.get("text") else None)
               for p in spec.get("punch", [])]

    brolls = []
    for b in spec.get("broll", []):
        t0, t1 = mp.out(b["from"]), mp.out(b["to"])
        if t0 < spec.get("hook_seconds", 3.6) + 0.4:        # never cover the hook with b-roll
            continue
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
    sfx = [(t, "2358", 0.30) for t, _ in pops] + [(b[0] - 0.55, "1489", 0.45 if b[4] == "card" else 0.3) for k, b in enumerate(brolls)
           if k == 0 or b[0] - brolls[k - 1][1] > 0.6] + \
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
    for k_, f_ in enumerate(fx):                         # rewind whoosh into every replay
        if f_:
            sfx.append((mp.off[k_] - 0.25, "1489", 0.5))
    # CUSTOM SOUND DESIGN: {"at": source time (or "at_out": output time), "id": "788", "vol": 0.8,
    #   "align": "start"|"peak" (peak = the sound's loudest moment lands exactly on "at"),
    #   "reverse": true (backwards impact = riser into the hit), "dur": seconds (trim + fade out)}
    for c_ in spec.get("sfx", []):
        t_ = float(c_["at_out"]) if "at_out" in c_ else mp.out(float(c_["at"]))
        rev = bool(c_.get("reverse"))
        if c_.get("align", "start") == "peak":
            t_ -= sfx_peak(str(c_["id"]), rev)
        sfx.append((t_, str(c_["id"]), float(c_.get("vol", 0.6)), {"reverse": rev, "dur": c_.get("dur")}))
    voice = (f"[0:a]{'adeclick,' if spec.get('declick', RAW) else ''}highpass=f=70,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120:makeup=2,"
             f"loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000,aformat=channel_layouts=stereo")
    if spec.get("music"):
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", spec["music"], "-t", "120", "-ac", "1", "-ar", "8000",
                              "-f", "f32le", "-"], capture_output=True).stdout
        ma = np.frombuffer(raw, np.float32)
        cs = np.concatenate([[0.0], np.cumsum(ma.astype(np.float64) ** 2)])   # 6 s moving RMS (direct convolve took minutes)
        env = np.sqrt(np.maximum(0, (cs[8000 * 6:] - cs[:-8000 * 6]) / (8000 * 6)))[::800]
        mstart = spec.get("music_start", float(np.argmax(env) * 0.1))
        bed = wd / "music_bed.wav"                       # pre-cut bed: input-side -ss + -stream_loop dropped audio on some tracks
        M.run(["ffmpeg", "-y", "-v", "error", "-stream_loop", "3", "-i", spec["music"], "-ss", f"{mstart:.2f}",
               "-t", f"{tot + 1:.3f}", "-ar", "48000", "-ac", "2", bed])
        inputs = ["-i", str(cutp), "-i", str(bed)]
        fc = [voice + ",asplit=2[v][sc]",
              f"[1:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{tot:.3f},"
              f"loudnorm=I={spec.get('music_db', -25)}:TP=-6,"
              f"afade=t=out:st={max(0, tot - 1.2):.3f}:d=1.2[mu]",
              f"[mu][sc]sidechaincompress=threshold=0.04:ratio={spec.get('duck_ratio', 4)}:attack=30:release=450[md]"]
        labs, base = ["[v]", "[md]"], 2
    else:                                                # vlogs: the original sound IS the moment - no music bed
        inputs, fc, labs, base = ["-i", str(cutp)], [voice + "[v]"], ["[v]"], 1
    for k, (t, sid, vol, *o_) in enumerate(sfx):
        o_ = o_[0] if o_ else {}
        inputs += ["-i", str(SFX / f"{sid}.mp3")]
        ms = max(0, int(t * 1000))
        trim = "areverse," if o_.get("reverse") else ""
        trim += f"atrim=start={-t:.3f},asetpts=PTS-STARTPTS," if t < 0 else ""
        if o_.get("dur"):
            d_ = float(o_["dur"]) - max(0.0, -t)
            trim += f"atrim=0:{d_:.3f},afade=t=out:st={max(0.0, d_ - 0.4):.3f}:d=0.4,"
        fc.append(f"[{k + base}:a]{trim}aresample=48000,aformat=channel_layouts=stereo,volume={vol},adelay={ms}|{ms}[s{k}]")
        labs.append(f"[s{k}]")
    fc.append(f"{''.join(labs)}amix=inputs={len(labs)}:normalize=0:duration=first,alimiter=limit=0.79:attack=1:level=false[out]")   # headroom: AAC overshoots
    mix = wd / "mix.m4a"
    M.run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", ";".join(fc), "-map", "[out]",
           "-t", f"{tot:.3f}", "-c:a", "aac", "-b:a", "192k", mix])

    # ---- video
    info = json.loads(M.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries",
                             "stream=width,height", "-of", "json", cutp]))["streams"][0]
    W, H = info["width"], info["height"]
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", cutp, "-f", "rawvideo", "-pix_fmt", "bgr24", "-"],
                           stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{OW}x{OH}",
                            "-r", str(FPS), "-i", "-", "-i", mix, "-c:v", "libx264", "-preset", "slow", "-crf", "14", "-tune", "film",
                            "-profile:v", "high", "-pix_fmt", "yuv420p", "-c:a", "copy", "-shortest",
                            "-movflags", "+faststart", spec["out"]], stdin=subprocess.PIPE)
    i = 0
    prev_key, base_z, key_start, jumps = None, 1.0, 0.0, 0
    _cur_piece, _piece_t = None, 0.0
    _last = None
    _hold_frames, _held = set(), None
    if spec.get("edit") == "v3":
        keys_seq = []
        for fi in range(int(mp.total * FPS) + 1):
            ts_, pc_ = mp.src(fi / FPS)
            keys_seq.append((M.shot_at(plan, ts_)[0], pc_))
        run_start = 0
        for fi in range(1, len(keys_seq) + 1):
            if fi == len(keys_seq) or keys_seq[fi][0] != keys_seq[run_start][0]:
                if run_start > 0 and (fi - run_start) <= 3:            # 1-3 frame sliver of another angle (longer = real cut, never freeze)
                    _hold_frames.update(range(run_start, fi))
                run_start = fi
    _need_drop, _cap_target, _cap_ci = (float(HOOK_DROP) if hook is not None else 0.0), None, -1
    hook_bottom = HOOK_TOP_Y + opaque_rows(hook)[1] if hook is not None else 0     # bottom of the visible title box
    portrait = M.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=width,height",
                      "-of", "csv=p=0:s=x", M.SRC]).strip().split("x")
    portrait = int(portrait[1]) > int(portrait[0])
    fr_over = spec.get("framing_at", [])

    def framing(ts_, shot_):
        """per-frame framing: fit (whole frame, blurred fill) | crop (locked) | track (smooth follow) | left | right"""
        for o in fr_over:
            if o["from"] <= ts_ < o["to"]:
                return o["mode"]
        if MOVIE or INSET:
            return "fit"
        fm_ = spec.get("framing", "auto")
        if fm_ != "auto":
            return fm_
        if portrait:
            return "crop"
        if shot_["mode"] == "split" and not spec.get("split", not RAW):
            return "fit"
        if RAW and not shot_.get("has_face", True):
            return "fit"                                 # no person on screen (POV / action): show the whole frame
        return "track" if RAW else "crop"
    pushes = [(mp.out(float(p_["from"])), mp.out(float(p_["to"])), float(p_.get("amount", 0.12))) for p_ in spec.get("push", [])]
    glitches = [(mp.out(float(g_["at"])), mp.out(float(g_["at"])) + float(g_.get("dur", 0.3)), float(g_.get("strength", 1.0)))
                for g_ in spec.get("glitch", [])]
    rbadge = [badge(f.get("label", "REPLAY"), dot=d_) if f else None for f in fx for d_ in (True, False)]
    cap_hi = (logo[1] - np.asarray(logo[0]).shape[0] / 2 - 12) if logo else OH - 90     # captions stop above the brand logo
    _first = True
    _prev_base, _prev_fb0, _nf_run, _fit = None, [], 0, 1.0
    _layout, _cur_lay, _lay_cap_y = {}, None, None
    face_log = {"frames": 0, "face_frames": 0, "caption_on_face": [], "hook_on_face": [], "speaker_shot_no_face": []}
    while True:
        buf = dec.stdout.read(W * H * 3)
        if len(buf) < W * H * 3:
            break
        t = i / FPS
        fr = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
        ts, piece = mp.src(t)
        si, shot = M.shot_at(plan, ts)
        if piece != _cur_piece:                          # new piece of the edit: note when it started
            _cur_piece, _piece_t = piece, t
        if t - _piece_t < 0.12:                          # first frames of a piece: shot analysis lags a frame or two -
            si2, shot2 = M.shot_at(plan, ts + 0.12)      # use the camera that actually fills this piece (no 2-frame wrong framing)
            if si2 != si:
                si, shot = si2, shot2
        if shot.get("mode") == "split" and spec.get("split_top") in ("left", "right"):   # the SPEAKER goes in the big top panel
            _a, _b = sorted([(shot["x1"], shot["y1"]), (shot["x2"], shot["y2"])])
            if spec["split_top"] == "right":
                _a, _b = _b, _a
            shot = dict(shot, x1=_a[0], y1=_a[1], x2=_b[0], y2=_b[1])
        fm = framing(ts, shot)
        rp = fx[piece]
        if fm in ("left", "right"):
            if shot["mode"] == "split":
                _p = sorted([(shot["x1"], shot["y1"]), (shot["x2"], shot["y2"])])[1 if fm == "right" else 0]
                shot = dict(shot, mode="single", x=_p[0], y=_p[1])
            else:
                shot = dict(shot, x=0.72 if fm == "right" else 0.28)
        elif fm in ("crop", "track") and shot["mode"] == "split":
            shot = dict(shot, mode="single", x=(shot["x1"] + shot["x2"]) / 2, y=(shot["y1"] + shot["y2"]) / 2)
        if (fm == "track" or MOVIE) and "tx" in shot and shot["mode"] == "single":
            shot = dict(shot, x=float(np.interp(ts, shot["tx"], shot["xx"])))
        if (si, piece) != prev_key:
            if prev_key is not None and prev_key[0] == si and t - key_start < 0.25:
                pass                                     # 2nd change within 0.25 s: never toggle the zoom twice (stutter)
            elif prev_key is not None and prev_key[0] == si:
                jumps += 1
                if spec.get("jump_zoom"):                  # alternate punch-in on same-camera cuts: hides the head jump
                    base_z = float(spec["jump_zoom"]) if jumps % 2 else 1.0
                else:
                    base_z = 1.0 if spec.get("edit") == "v3" else (1.06 if jumps % 2 else 1.0)
            else:
                base_z, jumps = 1.0, 0
            key_start, prev_key = t, (si, piece)
        # punch-in on impacts
        pz, shake = 0.0, (0, 0)
        for pt, _ in punches:
            if pt <= t < pt + 0.45 and (not CALM or round(pt, 3) in punch_fx):
                k = 1 - (t - pt) / 0.45
                pz = max(pz, 0.08 * k)
                shake = (int(14 * k * math.sin(t * 90)), int(10 * k * math.cos(t * 77)))
        z = base_z + (0.0 if CALM else min(0.03, (t - key_start) * 0.006)) + pz   # CALM: steady unless a punch has "fx"
        if rp:                                           # replay: punched in, slow push
            z *= rp["zoom"] + 0.04 * min(1.0, (t - mp.off[piece]) / 3.0)
        for pu_ in pushes:                               # slow dramatic push-in on a line
            if pu_[0] <= t < pu_[1] + 0.2:
                u_ = min(1.0, (t - pu_[0]) / max(0.1, pu_[1] - pu_[0]))
                z *= 1 + pu_[2] * (u_ * u_ * (3 - 2 * u_))
        _fit_bottom = None
        hf = spec.get("hook_focus")                      # "left"/"right": while the hook is up, one big face, no split
        if fm == "fit" and (not portrait or INSET):
            if INSET:
                img, _fit_bottom = compose_inset(fr, int(spec.get("inset_top", hook_bottom + 25 if hook is not None else 120)))
            elif MOVIE:                                    # movie-clip layout: whole frame, big, fixed position
                _cb = float(spec.get("src_crop_bottom", 0))   # hide the source's own burned-in subtitles / corner widgets
                if _cb > 0:
                    fr = np.ascontiguousarray(fr[:fr.shape[0] - int(fr.shape[0] * _cb)])
                _mx = next((float(r[2]) for r in spec.get("movie_x", []) if r[0] <= ts < r[1]), shot.get("x", 0.5))   # pinned crop centre
                _mz = next((float(r[3]) for r in spec.get("movie_x", []) if r[0] <= ts < r[1] and len(r) > 3),
                           float(spec.get("movie_zoom", 1.3)))
                _stk = next((r[2] for r in spec.get("stack_at", []) if r[0] <= ts < r[1]), spec.get("stack"))
                _sd = next((r[5] for r in spec.get("movie_x", []) if r[0] <= ts < r[1] and len(r) > 5 and r[5]), None)
                if _sd:                                    # facecams side by side (tier-board shows)
                    img, _fit_bottom = compose_side(fr, _sd, int(spec.get("side_top", spec.get("movie_top", 480))),
                                                    int(spec.get("side_h", 822)), _mz * z)
                elif _stk:                                 # stream clip: facecam / gameplay / guest panels stacked
                    img, _fit_bottom = compose_stack(fr, _stk, int(spec.get("movie_top", max(440, hook_bottom + 20))),
                                                     int(spec.get("stack_gap", 0)))
                else:
                    _mt = next((int(r[4]) for r in spec.get("movie_x", []) if r[0] <= ts < r[1] and len(r) > 4),
                               int(spec.get("movie_top", max(590, hook_bottom + 20))))   # per-shot top (e.g. a wider shot centred on the same line)
                    img, _fit_bottom = compose_wide(fr, _mx, _mt, _mz * z, center=False)
            else:
                img, _fit_bottom = compose_wide(fr, shot.get("x", 0.5) if z > 1.001 else 0.5,
                                                (hook_bottom + 30) if hook is not None else 420, z)
            shot = dict(shot, mode="fit")
        elif hf and shot["mode"] == "split" and t < hook_end + 0.3:
            Hs = fr.shape[0]
            pr = sorted([(shot["x1"], shot["y1"]), (shot["x2"], shot["y2"])])[1 if hf == "right" else 0]
            ch_p = min(Hs * 0.62, shot["fh"] * Hs * 3.2)
            img = M.compose(fr, {"mode": "single", "x": pr[0], "y": pr[1]}, max(1.002, Hs / (2.0 * ch_p)) * (1 + pz))
        else:
            lk = (si, piece, shot["mode"])
            img = compose_fit(fr, shot, (z * _layout[lk][0]) if (lk in _layout and shot["mode"] != "split") else (z if shot["mode"] != "split" else 1.0 + pz))
        # LAYOUT LOCKED PER SHOT (no per-frame re-framing = no wobble): pull back a little if needed so the face sits
        # just under the title and the caption fits right under the chin, nearer the centre
        lk = (si, piece, shot["mode"])
        fb0 = face_boxes(img)
        _br_on = any(b0 <= t < b1 for b0, b1, *_ in brolls)
        if not _br_on and shot["mode"] not in ("split", "fit"):
            if not fb0 and _prev_base is not None and _nf_run < 3:   # speaker vanishes for 1-3 frames (bad frame at a camera cut): hold
                img, fb0, _nf_run = _prev_base.copy(), _prev_fb0, _nf_run + 1
            elif fb0:
                _nf_run = 0
                _prev_base, _prev_fb0 = img.copy(), fb0
        if shot["mode"] not in ("split", "fit") and not _br_on and fb0:
            top_ = min(b[1] for b in fb0)
            if lk not in _layout:
                fh_ = max(b[3] - b[1] for b in fb0)
                f_ = max(0.72, min(1.0, (CAP_GOAL - 120 - (hook_bottom + 20)) / (fh_ / z)))   # sized on the UNzoomed face: jump-cut punch-ins stay visible
                if not spec.get("pullback", True):              # cinematic close-ups: stay full-bleed, no shrunken picture
                    f_ = 1.0
                if f_ < 0.995:                                  # re-frame wider once, then measure again
                    img = compose_fit(fr, shot, z * f_)
                    fb0 = face_boxes(img) or fb0
                    top_ = min(b[1] for b in fb0)
                _layout[lk] = [f_, max(-400.0, min(760.0, hook_bottom + 20 - top_)) if hook is not None else 0.0,
                               max(b[3] for b in fb0), 0]
            else:                                               # safety: only if he leans under the title for 6+ frames
                L_ = _layout[lk]
                L_[3] = L_[3] + 1 if top_ + L_[1] < hook_bottom - 40 else 0
                if L_[3] >= 6 and hook is not None:
                    L_[1], L_[3] = max(-400.0, min(760.0, hook_bottom + 20 - top_)), 0
            _cur_lay = _layout[lk]
        if lk not in _layout and shot["mode"] not in ("split", "fit") and not _br_on:
            _cur_lay = None                              # no face found in THIS shot: never reuse the last shot's framing
            _need_drop = 0.0 if hook is None or RAW else float(HOOK_DROP)
        if _cur_lay is not None:
            _need_drop = _cur_lay[1]
            _lay_cap_y = min(cap_hi - 110, max(CAP_GOAL - 60, _cur_lay[2] + _cur_lay[1] + 118))
        if not spec.get("reframe", True):                # cinematic: never slide the picture, the title sits over the top
            _need_drop = 0.0
        elif spec.get("max_drop") is not None:           # cinematic close-ups: slide down only a little, never lift
            _need_drop = float(min(max(_need_drop, 0.0), float(spec["max_drop"])))
        if _fit_bottom is not None:                      # fit layout: nothing to drop, captions under the video
            _need_drop, _lay_cap_y = 0.0, min(cap_hi - 110, _fit_bottom + (int(spec.get("cap_offset", -20)) if MOVIE else 150))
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
        bf = int(spec.get("bottom_fade", 420))           # hide set branding / sponsor logos on the desk at the bottom edge
        if bf:
            global _bf_mask
            if _bf_mask is None or _bf_mask.shape[0] != bf:
                _bf_mask = (np.clip(np.linspace(0, 1.15, bf), 0, 1) ** 1.4)[:, None, None].astype(np.float32)
            img[-bf:] = (img[-bf:].astype(np.float32) * (1 - 0.92 * _bf_mask)).astype(np.uint8)
        if shake != (0, 0):
            img = np.roll(img, shake, axis=(0, 1))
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
        for pt, _ in punches:                        # white flash
            if pt > 0 and pt <= t < pt + 0.1:
                a = 0.55 * (1 - (t - pt) / 0.1)
                img = cv2.addWeighted(img, 1 - a, np.full_like(img, 255), a, 0)

        # b-roll cards
        for t0, t1, bfr, bfps, style in brolls:
            if t0 <= t < t1 and bfr and style == "full":
                # full-screen cutaway: snap-zoom in, slow push, quick out
                fb = bfr[min(len(bfr) - 1, int((t - t0) * bfps))]
                u = (t - t0) / 0.14
                zz = (1.25 - 0.25 * ease_back(u, 1.2)) if u < 1 else 1.0 + 0.06 * (t - t0) / max(0.1, t1 - t0)
                full = M.cover(fb, OW, OH, zz)
                a = min(1.0, (t1 - t) / 0.08)
                img = full if a >= 1 else cv2.addWeighted(full, a, img, 1 - a, 0)
                img = np.ascontiguousarray(img)
                continue
            if t0 <= t < t1 and bfr:
                c = card(bfr[min(len(bfr) - 1, int((t - t0) * bfps))])
                u_in, u_out = (t - t0) / 0.28, (t1 - t) / 0.2
                s = ease_back(u_in) if u_in < 1 else (max(0.0, u_out) if u_out < 1 else 1.0)
                rot = 0.0 if CALM else -4 + 2 * math.sin((t - t0) * 2.2) + (1 - min(1, u_in)) * -10
                paste(img, scale_img(c, s, rot), OW / 2, max(560, hook_bottom + np.asarray(c).shape[0] / 2 + 25) + (0 if CALM else 10 * math.sin((t - t0) * 3)))   # below the title

        fbs = face_boxes(img)
        _br_on = any(b0 <= t < b1 for b0, b1, *_ in brolls)      # faces inside stock footage are not the speaker
        face_log["frames"] += 1
        if not _br_on and not fb0:
            face_log["speaker_shot_no_face"].append(round(t, 3))
        if fbs and not _br_on:
            face_log["face_frames"] += 1
            if hook is not None and t < hook_end and min(b[1] for b in fbs) < hook_bottom - 5:
                face_log["hook_on_face"].append(round(t, 2))
        # captions (exactly one chunk at a time)
        ci = bisect.bisect_right(starts, t) - 1
        if rp:                                           # replay: no captions (slowed speech), a REPLAY badge instead
            ci = -1
            bk = 2 * piece + (0 if int((t - mp.off[piece]) * 2.5) % 2 == 0 else 1)
            bi = rbadge[bk]
            paste(img, bi, 50 + bi.width / 2, (hook_bottom + 40 + bi.height / 2) if hook is not None else 200)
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
                                                        for fx0, fy0, fx1, fy1 in fbs)
                if MOVIE and spec.get("cap_below") and _fit_bottom is not None:   # face-cam / IRL streams: text UNDER the picture,
                    _sg = int(spec.get("stack_gap", 0))         # stacked panels: centred in the gap between them
                    _cap_ci, _cap_target, _hit = ci, float(min(cap_hi - h2, _fit_bottom + (_sg / 2 if _sg else h2 + 18))), False
                if spec.get("cap_fixed_y"):                   # ONE caption position for the whole clip: no jumping around faces
                    _cap_ci, _cap_target, _hit = ci, float(spec["cap_fixed_y"]), False
                # (other movie clips: the face check below moves a caption off any face it would cover)
                if ci != _cap_ci or _hit:                      # new caption, OR the face moved/came back (b-roll ended): re-place now
                    _cap_ci, _cap_target = ci, float(cy)
                    for fx0, fy0, fx1, fy1 in fbs:
                        if fx1 > cx0 and fx0 < cx1 and _cap_target + h2 > fy0 and _cap_target - h2 < fy1:
                            below, above = fy1 + h2 + 10, fy0 - h2 - 10
                            if below + h2 < cap_hi:
                                _cap_target = below
                            elif above - h2 > hook_bottom + 10:
                                _cap_target = above
                            else:
                                _cap_target = cap_hi - h2
                cy = _cap_target
                paste(img, scale_img(im, max(0.3, s), rot), OW / 2, cy)
                # log = text intruding into the real face (brows to chin, the detector box without safety padding)
                if any(fx1 - (fx1 - fx0) / 12 > cx0 and fx0 + (fx1 - fx0) / 12 < cx1 and cy + h2 - 10 > fy0 + (fy1 - fy0) * 0.08 / 1.13
                       and cy - h2 + 10 < fy0 + (fy1 - fy0) * 1.08 / 1.13 for fx0, fy0, fx1, fy1 in fbs):
                    face_log["caption_on_face"].append(round(t, 2))

        # emoji stickers
        for pt, em in pops:
            if pt <= t < pt + 1.4:
                u = (t - pt) / 0.3
                s = ease_back(u, 2.2) * (1 - max(0, (t - pt - 1.2) / 0.2))
                rot = 12 * math.sin((t - pt) * 9) * math.exp(-(t - pt) * 1.5)
                cy = (CAP_Y_SPLIT if shot["mode"] == "split" else CAP_Y) - 250 - 30 * min(1, (t - pt))
                if spec.get("pop_y"):                    # fixed sticker spot (e.g. the empty band under the picture: never on a face)
                    cy = float(spec["pop_y"]) - 30 * min(1, (t - pt))
                paste(img, scale_img(em, max(0.05, s), rot), OW / 2 + float(spec.get("pop_dx", 260)), cy)
        # punch stamps
        for pt, st in punches:
            if st is not None and pt <= t < pt + 1.1:
                s = 1.6 - 0.6 * ease_back((t - pt) / 0.18, 1.2)
                a = 1 - max(0, (t - pt - 0.9) / 0.2)
                paste(img, fade(scale_img(st, s, 6), a), OW / 2, float(spec.get("stamp_y", 1240 if logo else 1290)))
        # hook: drop in with bounce, pop out
        if hook is not None and t < hook_end + 0.2:
            if t < hook_end:
                yoff = 0
                hk = scale_img(hook, 1.0 + 0.10 * max(0.0, 1 - t / 0.15))
            else:
                k = (t - hook_end) / 0.2
                yoff, hk = 0, fade(scale_img(hook, 1 + 0.25 * k), 1 - k)
            if hk is not None:
                cy_h = HOOK_CY if HOOK_CY else HOOK_TOP_Y + hook.height / 2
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
            if prev_key is not None and jumps and not spec.get("jump_zoom") and key_start <= t < key_start + 3 / FPS and _last is not None:
                k = (t - key_start) * FPS
                a_ = [0.6, 0.3, 0.1][min(2, int(round(k)))]
                img = cv2.addWeighted(_last, a_, img, 1 - a_, 0)
            _last = img.copy() if t >= key_start + 2 / FPS or _last is None else _last
        for g0, g1, gk in glitches:                      # digital glitch hits
            if g0 <= t < g1:
                img = np.ascontiguousarray(glitch_fx(img, gk * (1 - 0.6 * (t - g0) / max(0.05, g1 - g0)), i))
        if i == 0:
            _first_out = img.copy()
        LOOP = float(spec.get("loop", 0.45))                 # seamless loop: last frames dissolve into frame 1
        if LOOP > 0 and t > tot - LOOP and i > 0:
            a_ = min(1.0, (t - (tot - LOOP)) / LOOP)
            a_ = a_ * a_ * (3 - 2 * a_)
            img = cv2.addWeighted(_first_out, a_, img, 1 - a_, 0)
        if spec.get("sfx_style", "ref") == "ref" and t < 0.16:     # whip blur-in on the opening (with the whoosh)
            k_ = 1 - t / 0.16
            zz = 1 + 0.08 * k_
            big = cv2.resize(img, (int(OW * zz), int(OH * zz)))
            y_, x_ = (big.shape[0] - OH) // 2, (big.shape[1] - OW) // 2
            img = cv2.GaussianBlur(big[y_:y_ + OH, x_:x_ + OW], (0, 0), 1 + 14 * k_)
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
               "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", tmp_out])
        Path(tmp_out).replace(spec["out"])
    json.dump(face_log, open(str(spec["out"]) + ".faces.json", "w"))
    print(f"   face visible {face_log['face_frames']}/{face_log['frames']} frames | caption on face: {len(face_log['caption_on_face'])} | hook on face: {len(face_log['hook_on_face'])}", flush=True)
    print("done", spec["out"], round(i / FPS / sp, 1), "s", flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
