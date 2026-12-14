"""Gentle Monster intelligent-eyewear campaign (ClipFarm brief, Dec 2026).
Footage: approved folder, 67 single-camera 16:9 pieces (work7/src/<creator>/<name>.mp4), transcripts in work7/tx/.
Each clip = pieces from one or more source files -> one 30 fps concat src + merged words, then the movie layout.
Brief rules baked in: one VERBATIM approved on-screen line (white text, black outline), the word "AI" never appears,
foreign speech is subtitled with its English meaning, hook in 2 s, bell on frame 1.
usage (from work7/):  python3 build.py [clip ...]   -> gm/<clip>.mp4 + gm/<clip>.words.json + v1/<clip>.json"""
import json, os, re, subprocess, sys
W, K = [255, 255, 255], [0, 0, 0]
ROOT = os.path.abspath(".")
def L(hf, cf, mode, pal, kw, radius=0.2, stroke=K):
    return {"base": "classic", "hook_font": hf, "hook": [[K, W]], "cap_font": cf, "mode": mode, "palette": pal,
            "kw": kw, "radius": radius, "tilt": 0, "stroke": stroke, "hook_outline": True}
base = {"edit": "raw", "layout": "movie", "work_dir": "v1", "max_len": 40, "trim_dead": 0, "hook_top": 70,
        "movie_zoom": 1.6, "loop": 0.0}
OPEN = [{"at_out": 0.0, "id": "931", "vol": 1.2}]

def src_of(name):
    for d in os.listdir("src"):
        p = f"src/{d}/{name}.mp4"
        if os.path.exists(p):
            return p
    raise SystemExit(name)

FIX = {"Lacey": "Lacy", "Lacey.": "Lacy.", "Lacey,": "Lacy,", "Rinaldo.": "Ronaldo.", "Rinaldo": "Ronaldo",
       "Malon.": "Marlon.", "stable": "Stable", "Jiminal": "Gemini"}
BANNED = re.compile(r"^(ai|a\.i\.|ful)[.,!?]*$|meta|smart ?glasses", re.I)   # "ful": unclear word, dropped

# English meaning of foreign speech, burned in over the same time span (brief: subtitle both sides)
TRANS = {
    "Lacy_02-39-19_1419_translation": [
        (15.45, 25.95, "Strasbourg is a city on the border between France and Germany, and it's the capital of "
                       "Christmas. It's well known because it has the oldest Christmas market in the world.")],
    "JasonTheWeen_01-27-27_1421_translation_edited": [
        (3.1, 9.6, "First, when we go to a friend's house, we usually bring rolls of toilet paper."),
        (11.2, 14.8, "When we go to a friend's house. We bring it as a gift.")],
}

def words_for(name):
    ws = json.load(open(f"tx/{name}.words.json"))
    for a, b, text in TRANS.get(name, []):
        ws = [w for w in ws if not (a - 0.05 <= w["s"] < b)]
        toks = text.split(); step = (b - a) / len(toks)
        ws += [{"w": t, "s": round(a + i * step, 2), "e": round(a + (i + 1) * step - 0.02, 2)} for i, t in enumerate(toks)]
    out = []
    for w in sorted(ws, key=lambda x: x["s"]):
        t = FIX.get(w["w"].strip(), w["w"].strip())
        if BANNED.search(t):
            continue
        out.append(dict(w, w=t))
    return out

C = {}
# key: pieces [(file, a, b)], on-screen line, post caption, look, extra spec
C["g01_lacy_french"] = dict(
    pieces=[("Lacy_02-40-45_1420_translation", 1.10, 15.50), ("Lacy_02-39-19_1419_translation", 15.30, 25.98),
            ("Lacy_02-39-19_1419_translation", 30.20, 31.98), ("Lacy_02-42-03_1422_translation", 4.60, 16.95)],
    line="Gentle Monster eyewear translating French in real time", cap="c2",
    look=L("Anton-Regular.ttf", "Poppins-ExtraBold.ttf", "box", [[37, 99, 235]], [250, 204, 21], 0.3),
    kw=["NUTS", "ENGLISH", "FRENCH", "CRAZY", "REVOLUTIONARY", "CHRISTMAS"], pops=[(2.0, "exploding"), (37.0, "scream")])
C["g02_group_marlon"] = dict(
    pieces=[("Marlon_01-01-45_1447_translation", 38.25, 43.75), ("Marlon_01-00-45_1446_translation", 56.50, 60.0),
            ("Marlon_01-01-45_1447_translation", 0.0, 3.40), ("Marlon_01-01-45_1447_translation", 19.60, 27.60),
            ("Marlon_01-01-45_1447_translation", 43.75, 54.40)],
    line="two languages, one conversation, zero translators", cap="c12",
    look=L("BebasNeue-Regular.ttf", "LilitaOne-Regular.ttf", "color", [[16, 185, 129]], [253, 224, 71], 0.2),
    kw=["CONVERSATION", "CRAZY", "INSANE", "WORKS", "DADDY", "LANGUAGES"], pops=[(1.5, "fire"), (25.0, "rofl")])
C["g03_group_lacy"] = dict(
    pieces=[("Lacy_03-07-52_1448_translation", 23.02, 26.35), ("Lacy_03-04-08_1444_translation", 33.30, 37.70),
            ("Lacy_03-04-08_1444_translation", 44.90, 51.05), ("Lacy_03-07-52_1448_translation", 26.40, 38.20)],
    line="Gentle Monster's intelligent eyewear just translated a whole conversation", cap="c27",
    look=L("Oswald[wght].ttf", "Montserrat-ExtraBold.ttf", "box", [[219, 39, 119]], [125, 211, 252], 0.25),
    kw=["CONVERSATION", "INSANE", "CRAZY", "WORKS", "JASON", "LACY", "DADDY"], pops=[(1.5, "exploding"), (20.0, "rofl")])
C["g04_ron_swedish"] = dict(
    pieces=[("StableRonaldo_02-51-14_1406_translation", 29.22, 35.30), ("StableRonaldo_02-51-14_1406_translation", 12.90, 24.10),
            ("StableRonaldo_02-51-14_1406_translation", 35.30, 40.50)],
    line="Gentle Monster's intelligent eyewear translated that instantly", cap="c20",
    look=L("Oswald[wght].ttf", "Poppins-Black.ttf", "color", [[245, 158, 11]], [134, 239, 172], 0.2),
    kw=["CRAZIEST", "TELLING", "TALKING", "SWEDEN", "GOOD", "KIDDING"], pops=[(4.0, "exploding")])
C["g05_marlon_accent"] = dict(
    pieces=[("Marlon_00-25-43_1411_translation", 18.30, 22.85), ("Marlon_00-25-43_1411_translation", 5.10, 11.00),
            ("Marlon_00-25-43_1411_translation", 27.00, 38.60)],
    line="Gentle Monster made eyewear that talks back", cap="c6",
    look=L("LilitaOne-Regular.ttf", "Lexend[wght].ttf", "box", [[124, 58, 237]], [253, 186, 116], 0.35),
    kw=["SURPRISED", "CRAZY", "WILD", "ACCENT", "SWEDISH", "SKÅNSKA"], pops=[(1.0, "flushed"), (19.5, "fire")])
C["g06_ron_ocean"] = dict(
    pieces=[("StableRonaldo_03-05-15_1420_gemini", 2.40, 4.42), ("StableRonaldo_03-05-15_1420_gemini", 10.30, 21.30),
            ("StableRonaldo_03-06-03_1421_gemini", 1.30, 9.45), ("StableRonaldo_03-06-03_1421_gemini", 15.20, 23.90)],
    line="Gentle Monster's intelligent eyewear knew exactly what he was looking at", cap="c3",
    look=L("BebasNeue-Regular.ttf", "Oswald[wght].ttf", "color", [[6, 182, 212]], [250, 204, 21], 0.2),
    kw=["ACCURATE", "SMART", "INTELLIGENT", "CRAZY", "OCEAN", "WALL", "TRICK"], pops=[(12.0, "eyes"), (28.0, "exploding")])
C["g07_ron_best_looking"] = dict(
    pieces=[("StableRonaldo_02-43-16_1358_gemini", 3.55, 14.90), ("StableRonaldo_02-43-16_1358_gemini", 19.90, 22.15),
            ("StableRonaldo_02-43-16_1358_gemini", 45.40, 55.75)],
    line="he did not expect Gemini to know that", cap="c17",
    look=L("Bangers-Regular.ttf", "Poppins-ExtraBold.ttf", "box", [[220, 38, 38]], [254, 240, 138], 0.25),
    kw=["WORKS", "SICK", "74", "RONALDO", "BEST", "LOOKING", "TWITCH"], pops=[(4.5, "eyes"), (23.5, "rofl")])
C["g08_marlon_mayo"] = dict(
    pieces=[("Marlon_00-33-23_1419_gemini", 16.70, 22.20), ("Marlon_00-33-23_1419_gemini", 1.50, 11.35),
            ("Marlon_00-33-23_1419_gemini", 24.10, 29.60)],
    line="Gemini answering through Gentle Monster eyewear", cap="c22",
    look=L("Poppins-Black.ttf", "LilitaOne-Regular.ttf", "color", [[234, 179, 8]], [244, 114, 182], 0.3, stroke=K),
    kw=["JAPANESE", "KOREAN", "CORRECTED", "ATTITUDE", "MAYO", "MAYONNAISE"], pops=[(2.5, "rofl"), (19.0, "skull")])
C["g09_silky_painting"] = dict(
    pieces=[("Silky_01-14-08_1447_reaction", 25.80, 29.30), ("Silky_01-14-08_1447_reaction", 8.00, 25.30),
            ("Silky_01-14-08_1447_reaction", 55.60, 57.95)],
    line="he asked Gemini about the painting and lost it", cap="c10",
    look=L("Anton-Regular.ttf", "Lexend[wght].ttf", "box", [[236, 72, 153]], [196, 181, 253], 0.3),
    kw=["INSANE", "PINK", "MOUNTAIN", "CLOUDS", "CRAZIEST", "PICTURE"], pops=[(1.0, "exploding"), (21.5, "fire")])
C["g10_silky_need_these"] = dict(
    pieces=[("Silky_01-15-50_1449_reaction", 31.80, 42.10), ("Silky_01-15-50_1449_reaction", 5.60, 9.25),
            ("Silky_01-15-50_1449_reaction", 50.35, 58.80)],
    line="Silky can't get over Gentle Monster's intelligent eyewear", cap="n_silky_creative",
    look=L("ArchivoBlack-Regular.ttf", "Poppins-Black.ttf", "color", [[34, 197, 94]], [253, 230, 138], 0.2),
    kw=["CRAZY", "INSANE", "LIFE", "IMMEDIATELY", "FRENCH", "EVERYWHERE"], pops=[(1.0, "scream"), (16.0, "eyes")])
C["g11_silky_languages"] = dict(
    pieces=[("Silky_00-59-55_1433_translation_edited", 41.40, 45.25), ("Silky_00-58-55_1432_translation", 5.40, 7.75),
            ("Silky_00-58-55_1432_translation", 11.20, 15.50), ("Silky_00-58-55_1432_translation", 22.80, 25.60),
            ("Silky_00-58-55_1432_translation", 31.52, 32.95), ("Silky_00-59-55_1433_translation_edited", 3.70, 5.70),
            ("Silky_00-59-55_1433_translation_edited", 36.40, 39.85)],
    line="no way Gentle Monster eyewear can do this", cap="c7",
    look=L("BebasNeue-Regular.ttf", "Montserrat-ExtraBold.ttf", "box", [[14, 165, 233]], [250, 204, 21], 0.25),
    kw=["SMART", "INSANE", "JAPANESE", "KOREAN", "BENGALI", "CHINESE"], pops=[(1.0, "eyes"), (20.0, "exploding")])
C["g12_jason_korean"] = dict(
    pieces=[("JasonTheWeen_01-29-04_1422_translation", 13.60, 18.60), ("JasonTheWeen_01-27-27_1421_translation_edited", 3.00, 14.85),
            ("JasonTheWeen_01-29-04_1422_translation", 31.25, 34.50)],
    line="Jason vs the language barrier with Gentle Monster eyewear", cap="c27b",
    look=L("Oswald[wght].ttf", "LilitaOne-Regular.ttf", "color", [[168, 85, 247]], [134, 239, 172], 0.2),
    kw=["TECHNOLOGY", "INCREDIBLE", "DAD", "GIFT", "FRIEND'S"], pops=[(1.5, "fire"), (18.5, "rofl")])
C["g13_lacy_mind_blown"] = dict(
    pieces=[("Lacy_02-51-26_1431_translation", 2.30, 13.45), ("Lacy_02-51-26_1431_translation", 17.10, 28.55),
            ("Lacy_02-51-26_1431_translation", 36.70, 40.00)],
    line="Lacy was NOT ready for Gentle Monster's new eyewear", cap="n_lacy_firsthand",
    look=L("Montserrat-Black.ttf", "Poppins-ExtraBold.ttf", "box", [[249, 115, 22]], [254, 240, 138], 0.3),
    kw=["INSANE", "NUTS", "FLUENT", "CONVERSATION", "MIND", "PAIR", "LANGUAGES"], pops=[(1.5, "exploding"), (19.0, "scream")])
C["g14_lips_so_nice"] = dict(
    pieces=[("Marlon_00-47-34_1433_translation", 37.70, 59.35)],
    line="Gentle Monster's intelligent eyewear did the translating for him", cap="c12b",
    look=L("LilitaOne-Regular.ttf", "Oswald[wght].ttf", "color", [[244, 63, 94]], [253, 224, 71], 0.3),
    kw=["LIPS", "NICE", "CUTE", "KISS", "WORKS", "ACCENT"], pops=[(1.2, "flushed"), (12.5, "rofl")])
C["g15_ron_korean"] = dict(
    pieces=[("StableRonaldo_03-13-00_1428_translation", 1.20, 6.55), ("StableRonaldo_03-08-00_1423_translation", 1.30, 6.40),
            ("StableRonaldo_03-08-00_1423_translation", 14.00, 20.00), ("StableRonaldo_03-13-00_1428_translation", 10.95, 18.70)],
    line="Gentle Monster eyewear powered by Gemini translating Korean live", cap="c20b",
    look=L("Anton-Regular.ttf", "Montserrat-ExtraBold.ttf", "box", [[5, 150, 105]], [252, 211, 77], 0.2),
    kw=["INSANE", "FAST", "COOL", "KOREAN", "LANGUAGES", "EVERYTHING"], pops=[(1.0, "exploding"), (21.0, "eyes")])

def wrap(line, width=20):
    """split the approved line into 2-3 balanced lines; the words and their case stay exactly as approved"""
    ws = line.split(); best = None
    for k in (2, 3):
        import itertools
        for cuts in itertools.combinations(range(1, len(ws)), k - 1):
            parts = [" ".join(ws[a:b]) for a, b in zip((0,) + cuts, cuts + (len(ws),))]
            sc = max(len(p) for p in parts) + (6 if k == 3 else 0)
            if best is None or sc < best[0]:
                best = (sc, parts)
    return best[1]

# one fixed caption height per clip, picked by face scan (/home/user/scan/capy.py): fewest frames with a caption over a face
CAPY = {"g01_lacy_french": 1420, "g02_group_marlon": 1340, "g03_group_lacy": 1340, "g06_ron_ocean": 1575,
        "g08_marlon_mayo": 1440, "g09_silky_painting": 1240, "g10_silky_need_these": 1440, "g13_lacy_mind_blown": 1440}

def build_src(n, pieces):
    files = list(dict.fromkeys(p[0] for p in pieces))
    out = f"gm/{n}.mp4"
    offs, t = {}, 0.0
    for f in files:
        offs[f] = t
        t += float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src_of(f)],
                                  capture_output=True, text=True).stdout)
    if not os.path.exists(out):
        cmd = ["ffmpeg", "-y", "-v", "error"]
        for f in files:
            cmd += ["-i", src_of(f)]
        fc = "".join(f"[{i}:v]fps=30,scale=1920:1080,setsar=1[v{i}];[{i}:a]aresample=48000[a{i}];" for i in range(len(files)))
        fc += "".join(f"[v{i}][a{i}]" for i in range(len(files))) + f"concat=n={len(files)}:v=1:a=1[v][a]"
        cmd += ["-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "14", "-preset", "veryfast",
                "-c:a", "aac", "-b:a", "256k", out]
        subprocess.run(cmd, check=True)
    ws = []
    for f in files:
        ws += [dict(w, s=round(w["s"] + offs[f], 3), e=round(w["e"] + offs[f], 3)) for w in words_for(f)]
    json.dump(ws, open(f"gm/{n}.words.json", "w"))
    return offs

os.makedirs("gm", exist_ok=True); os.makedirs("v1", exist_ok=True)
for n, d in C.items():
    if len(sys.argv) > 1 and n not in sys.argv[1:]:
        continue
    offs = build_src(n, d["pieces"])
    segs = [[round(a + offs[f], 3), round(b + offs[f], 3), "exact"] for f, a, b in d["pieces"]]
    out_t = 0.0; pops = []
    for at, em in d["pops"]:                               # pops are given in OUTPUT seconds -> map to source time
        acc = 0.0
        for a, b, _ in segs:
            if acc + (b - a) > at:
                pops.append({"at": round(a + at - acc, 2), "emoji": em}); break
            acc += b - a
    s = dict(base, name=n, src=f"{ROOT}/gm/{n}.mp4", words=f"{ROOT}/gm/{n}.words.json", out=f"out/{n}.mp4",
             segments=segs, hook_lines=[[x, "white"] for x in wrap(d["line"])], keywords=d["kw"], punch=[{"at": segs[0][0] + 0.3, "fx": True}],
             sfx=OPEN, emoji_pops=[], look=d["look"],
             movie_top=540 if len(wrap(d["line"])) == 3 else 430,
             cap_fixed_y=CAPY.get(n, 1250 if len(wrap(d["line"])) == 3 else 1180))   # captions near mid-screen (~y 1060), face check moves them off faces   # video starts under the title; no emoji over faces
    json.dump(s, open(f"v1/{n}.json", "w"), indent=1)
    print(n, round(sum(b - a for a, b, _ in segs), 1), "s")
