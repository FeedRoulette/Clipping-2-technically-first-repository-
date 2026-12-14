"""mp_render.py SPEC.json  -- Instagram 'boxed' layout for brief clips (MyPip, Dec 14).
Black 1080x1920, 16:9 source in the middle (full width), hook above in white with yellow key words,
word-by-word captions under the video (active word yellow). Hook + captions on screen for the whole clip.
Captions come from transcribing the CUT audio, so their times are already on the output timeline.
spec: {src, edl:[[a,b],..], speed, hook:"line1\\Nline2 with *yellow* words", out, fixes:{wrong:right}}"""
import json, os, re, subprocess, sys

spec = json.load(open(sys.argv[1]))
SRC, EDL, SP, OUT = spec["src"], spec["edl"], spec.get("speed", 1.1), spec["out"]
work = OUT[:-4] + "_work"; os.makedirs(work, exist_ok=True)
FPS_IN = 30000 / 1001
W, H, VW = 1080, 1920, 1080
VH = 608; VY = (H - VH) // 2            # video box 656..1264
FONTS = "/tmp/claude-0/v2/code/fonts"

# 1. cut + speed (no text yet)
cut = f"{work}/cut.mp4"
args, fc, cat = ["ffmpeg", "-v", "error", "-y"], [], ""
for i, (a, b) in enumerate(EDL):
    args += ["-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", SRC]
    d = b - a
    # no flash frames: a shot change within 0.35 s of an edge -> hold the frame of the main shot there
    SH = [float(x) for x in open(spec.get("shots", "/tmp/claude-0/v2/mypip/work/shots.txt"))]
    s0 = max([x for x in SH if a < x < a + 0.35] or [a]); s1 = min([x for x in SH if b - 0.35 < x < b] or [b])
    hold = ""
    if s0 > a: hold += f",trim=start={s0-a+0.02:.3f},setpts=PTS-STARTPTS,tpad=start_duration={s0-a+0.02:.3f}:start_mode=clone"
    if s1 < b: hold += f",trim=end={s1-a-0.02:.3f},tpad=stop_duration={b-s1+0.05:.3f}:stop_mode=clone,trim=duration={d:.3f}"
    if hold: print(f"hold piece {i}: shot change at {s0 if s0>a else ''} {s1 if s1<b else ''}")
    fc.append(f"[{i}:v]setpts=PTS-STARTPTS,fps={FPS_IN}{hold}[v{i}]")
    fc.append(f"[{i}:a]asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={d-0.015:.3f}:d=0.015[a{i}]")
    cat += f"[v{i}][a{i}]"
n = len(EDL)
fc.append(f"{cat}concat=n={n}:v=1:a=1[vc][ac]")
fc.append(f"[vc]setpts=PTS/{SP}[vs]")
fc.append(f"[ac]atempo={SP},loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[as]")
args += ["-filter_complex", ";".join(fc), "-map", "[vs]", "-map", "[as]", "-r", f"{FPS_IN*SP:.4f}",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-c:a", "aac", "-b:a", "192k", cut]
subprocess.run(args, check=True)
dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", cut],
                           capture_output=True, text=True).stdout)

# 2. words of the cut audio
wj = f"{work}/words.json"
if not os.path.exists(wj) or spec.get("retx"):
    from faster_whisper import WhisperModel
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", cut, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                         capture_output=True).stdout
    au = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    m = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8")
    segs, _ = m.transcribe(au, language="en", word_timestamps=True, beam_size=5, condition_on_previous_text=False,
                           initial_prompt="MyPip, Dragons' Den, Michele, Arlene, vibe coding, PhDs, hackathons, $100,000, 5%.")
    ws = [{"w": w.word.strip(), "s": round(w.start, 3), "e": round(w.end, 3)} for s in segs for w in s.words]
    json.dump(ws, open(wj, "w"), indent=0)
ws = json.load(open(wj))
if os.path.exists(f"{work}/words_fixed.json"):
    ws = json.load(open(f"{work}/words_fixed.json"))
fx = {"Michelle": "Michele", "MyPIP": "MyPip", "Mypip": "MyPip", "mypip": "MyPip", "ipad": "iPad", "iPod": "iPad"}
fx.update(spec.get("fixes", {}))
# merge split tokens like "$100" ",000" / "5" "%" / "sub" "-agents"
M = []
for w in ws:
    t = w["w"]
    if M and (t[:1] in ",%" or (t.startswith("-") and len(t) > 1)) and not t.startswith("--"):
        M[-1]["w"] += t; M[-1]["e"] = w["e"]; continue
    M.append(dict(w))
# phrase fixes: [old, new] on consecutive words (punctuation-insensitive); new "" deletes them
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
                M[i]["w"] = new
                for k in range(1, len(ow)): M[i + k]["w"] = None
M = [w for w in M if w["w"]]
for w in M:
    core = re.sub(r"[^\w$%'-]", "", w["w"])
    for k, v in fx.items():
        if core == k: w["w"] = w["w"].replace(k, v)
json.dump(M, open(f"{work}/words_used.json", "w"), indent=0)

# 3. ASS: hook + captions
def ts(t):
    t = max(0, t); h = int(t // 3600); m_ = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m_:02d}:{s:05.2f}"
YEL, WHT = "&H0000D4FF&", "&H00FFFFFF&"
hook = spec["hook"]
hook_ass = re.sub(r"\*(.+?)\*", lambda m: "{\\c" + YEL + "}" + m.group(1) + "{\\c" + WHT + "}", hook)
from PIL import ImageFont
def _fit(lines, cap, maxw):
    sz = cap
    while sz > 40:
        f = ImageFont.truetype(f"{FONTS}/Montserrat-Black.ttf", sz)
        if max(f.getlength(re.sub(r"\*", "", l)) for l in lines) <= maxw: break
        sz -= 2
    return sz
hs = _fit(hook.split("\\N"), spec.get("hook_max", 96), 960)
print("hook size", hs)
L = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 2", "ScaledBorderAndShadow: yes", "",
     "[V4+ Styles]",
     "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
     f"Style: Hook,Montserrat Black,{hs},&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,2,60,60,0,1",
     f"Style: Cap,Montserrat Black,{spec.get('cap_size', 88)},&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,5,0,8,40,40,0,1",
     "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
L.append(f"Dialogue: 0,{ts(0)},{ts(dur+1)},Hook,,0,0,0,,{{\\pos(540,{VY-48})\\fsp1}}{hook_ass}")
# group words: <= 3 words, <= 16 chars, break on sentence end or a gap > 0.35 s
groups, g = [], []
for i, w in enumerate(M):
    g.append(w)
    nxt = M[i + 1] if i + 1 < len(M) else None
    txt = " ".join(x["w"] for x in g)
    end = (w["w"][-1:] in ".?!,") or nxt is None or (nxt["s"] - w["e"] > 0.35) or len(g) >= 3 \
        or len(txt + " " + (nxt["w"] if nxt else "")) > 15
    if end: groups.append(g); g = []
CY = VY + VH + 70
for gi, g in enumerate(groups):
    g_end = groups[gi + 1][0]["s"] if gi + 1 < len(groups) else dur
    if gi + 1 < len(groups) and g_end - g[-1]["e"] > 0.6: g_end = g[-1]["e"] + 0.3
    for j, w in enumerate(g):
        s = w["s"] if j else (g[0]["s"] if gi else 0)
        e = g[j + 1]["s"] if j + 1 < len(g) else g_end
        parts = []
        for k, x in enumerate(g):
            parts.append(("{\\c" + YEL + "}" if k == j else "{\\c" + WHT + "}") + x["w"])
        L.append(f"Dialogue: 1,{ts(s)},{ts(e)},Cap,,0,0,0,,{{\\pos(540,{CY})}}" + " ".join(parts))
ass = f"{work}/subs.ass"; open(ass, "w").write("\n".join(L) + "\n")

# 4. compose
vf = (f"[0:v]scale={VW}:{VH}:flags=lanczos,setsar=1[v];color=black:s={W}x{H}:r={FPS_IN*SP:.4f}[bg];"
      f"[bg][v]overlay=0:{VY}:shortest=1,ass={ass}:fontsdir={FONTS},format=yuv420p[o]")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", cut, "-filter_complex", vf, "-map", "[o]", "-map", "0:a",
                "-c:v", "libx264", "-preset", "medium", "-crf", "17", "-profile:v", "high", "-c:a", "copy",
                "-movflags", "+faststart", OUT], check=True)
print("done", OUT, f"{dur:.2f}s", " ".join(w["w"] for w in M))
