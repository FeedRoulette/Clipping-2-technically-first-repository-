"""CLASH (House of Highlights) - "Do 4 CFB Experts Agree on The Top 25 Players of All Time?" (ClipFarm brief, Dec 2026).
One 73-min source (work8/src/cfb.mp4, 1920x1080 29.97), transcript work8/tx/cfb.words.json.
The show cuts between two-shots (2 people) and a tier-board graphic with 4 facecams on the sides, so the crop is set per shot:
two-shots at zoom 1.3 (both people in frame), board shots at zoom 1.0 (whole board + all 4 cams) centred on the same line.
Brief rules: positive, brand safe, no swearing, no mocking, CLASH only.
usage (from work8/):  python3 build.py [clip ...]  -> v1/<clip>.json"""
import json, os, sys
import numpy as np
W, K = [255, 255, 255], [0, 0, 0]
ROOT = os.path.abspath(".")
SRC = f"{ROOT}/src/cfb.mp4"
OPEN = [{"at_out": 0.0, "id": "931", "vol": 1.2}]
TOP, ZOOM, X = 480, 1.3, 0.47
VH = int(round(1080 * 1080 / (1920 / ZOOM)))            # two-shot video height
BOARD_TOP = TOP + (VH - 608) // 2                        # board (zoom 1.0, 608 tall) centred on the same line

def L(hf, cf, mode, hook_bg, hook_fg, pal, kw, radius=0.25):
    return {"base": "classic", "hook_font": hf, "hook": [[hook_bg, hook_fg]], "cap_font": cf, "mode": mode,
            "palette": pal, "kw": kw, "radius": radius, "tilt": 0, "stroke": K}

FIX = {"Sue": "Suh", "Su": "Suh", "Sue's": "Suh's", "sue": "Suh", "su": "Suh", "Nguyen": "Newton", "Nguyen,": "Newton,",
       "Liner": "Leinart", "davante": "DeVonta", "Devontae": "DeVonta", "clowny": "Clowney", "tavon": "Tavon",
       "austin": "Austin", "desmond": "Desmond", "ohio": "Ohio", "state": "State", "ed": "Ed", "reed": "Reed",
       "s": "S", "f": "F", "a": "A", "i": "I", "i'll": "I'll", "i'm": "I'm", "cam": "Cam", "tim": "Tim",
       "travis": "Travis", "hunter": "Hunter", "louisville": "Louisville", "lamar": "Lamar", "fitz": "Fitz"}

def fixed_words():
    out = f"{ROOT}/tx/cfb_fixed.words.json"
    ws = json.load(open("tx/cfb.words.json"))
    res = []
    for w in ws:
        t = w["w"].strip(); core = t.rstrip(".,!?"); tail = t[len(core):]
        if core.endswith("'s") and core[:-2] in ("Sue", "sue"):
            core = "Suh's"
        res.append(dict(w, w=FIX.get(core, core) + tail))
    json.dump(res, open(out, "w"))
    return out

BOARD = np.load("board.npy")                             # 2 fps tier-board detector (scan/strip + board run)
BOARD_EXTRA = [(4319.28, 4352.0)]                        # final full-board layout (different graphic, same 4 cams)
_cap = None
def exact_cut(t0, t1):
    """the camera cut between two 2 fps samples: the frame with the biggest change in [t0, t1]"""
    import cv2
    global _cap
    _cap = _cap or cv2.VideoCapture(SRC)
    _cap.set(cv2.CAP_PROP_POS_MSEC, (t0 - 0.05) * 1000)
    prev, best = None, (0, t1)
    while True:
        t = _cap.get(cv2.CAP_PROP_POS_MSEC) / 1000
        ok, f = _cap.read()
        if not ok or t > t1 + 0.05:
            break
        g = cv2.resize(f, (96, 54)).astype(int)
        if prev is not None:
            d = float(np.abs(g - prev).mean())
            if d > best[0]:
                best = (d, t)
        prev = g
    return round(best[1] - 0.005, 3)

def is_board(t):
    return any(a <= t < b for a, b in BOARD_EXTRA) or bool(BOARD[min(int(t * 2), len(BOARD) - 1)])

def movie_x(segs):
    rows = []
    for a, b, _ in segs:
        cuts = [a]
        k = int(a * 2)
        while (k + 1) / 2 < b:                           # sample k covers [k/2, (k+1)/2)
            if is_board(k / 2) != is_board((k + 1) / 2):
                c = exact_cut(k / 2, (k + 1) / 2 + 0.5)
                if a < c < b:
                    cuts.append(c)
            k += 1
        for x0, x1 in BOARD_EXTRA:
            if a < x0 < b:
                cuts.append(x0)
        cuts = sorted(set(cuts)) + [b]
        for t, u in zip(cuts, cuts[1:]):
            on = is_board((t + u) / 2)
            rows.append([round(t, 3), round(u, 3), 0.5, 1.0, BOARD_TOP] if on else [round(t, 3), round(u, 3), X, ZOOM, TOP])
    return rows

C = {}
C["c01_tebow_deceptive"] = dict(
    segs=[(3105.70, 3128.05), (3201.98, 3216.75)],
    hook=["TEBOW OVER TRAVIS,", "BO AND REGGIE?!"], music="136",
    look=L("Anton-Regular.ttf", "Poppins-ExtraBold.ttf", "box", [234, 88, 12], W, [[37, 99, 235]], [250, 204, 21]),
    kw=["TEBOW", "LOCK", "SCREEN", "80", "DECEPTIVE", "STATISTIC", "QUARTERBACKS"])
C["c02_cam_hating"] = dict(
    segs=[(3348.64, 3354.55), (3376.10, 3385.50), (3369.25, 3372.95), (3492.30, 3499.45)],
    hook=["Y'ALL CAN'T BE", "HATING ON CAM"], music="51",
    look=L("BebasNeue-Regular.ttf", "LilitaOne-Regular.ttf", "color", [29, 78, 216], [253, 224, 71], [[16, 185, 129]], [253, 224, 71]),
    kw=["CAM", "SERIOUS", "HATING", "DRAGGED", "RUSHMORE", "S", "NEWTON"])
C["c03_tebow_goes_down"] = dict(
    segs=[(4314.75, 4329.70), (4276.80, 4288.20), (4330.90, 4344.45)],
    hook=["DESMOND HOWARD GOT", "THE FINAL S TIER CALL"], music="78",
    look=L("Oswald[wght].ttf", "Montserrat-ExtraBold.ttf", "box", [220, 38, 38], W, [[124, 58, 237]], [125, 211, 252]),
    kw=["TEBOW", "DOWN", "SIMPLE", "CAM", "JOE", "TRAVIS", "REAL", "STORY"])
C["c04_desmond_destroyed"] = dict(
    segs=[(2725.05, 2734.40), (2610.70, 2614.55), (2633.00, 2650.30), (2797.50, 2803.30)],
    hook=["RANKING DESMOND", "WITH DESMOND IN THE ROOM"], music="595",
    look=L("Anton-Regular.ttf", "Poppins-Black.ttf", "color", [250, 204, 21], K, [[234, 179, 8]], [244, 114, 182]),
    kw=["DESTROYED", "ARCHIE", "RECUSE", "93", "PUNT", "POSE", "OHIO", "STATE"])
C["c05_tavon_mixtape"] = dict(
    segs=[(1872.50, 1881.42), (1893.90, 1913.55), (1926.95, 1933.30)],
    hook=["TAVON AUSTIN: BEST", "COLLEGE MIXTAPE EVER?"],
    look=L("Bangers-Regular.ttf", "Lexend[wght].ttf", "box", [168, 85, 247], W, [[236, 72, 153]], [253, 230, 138]),
    kw=["MIXTAPE", "MUSIC", "HIGHLIGHTS", "SPECIALIST", "F", "DONE"])
C["c06_travis_only_player"] = dict(
    segs=[(2125.25, 2127.95), (2141.50, 2150.15), (2204.15, 2226.78), (2268.80, 2274.72)],
    hook=["TRAVIS HUNTER:", "S TIER OR A TIER?"],
    look=L("BebasNeue-Regular.ttf", "Oswald[wght].ttf", "color", K, [253, 224, 71], [[6, 182, 212]], [250, 204, 21]),
    kw=["TRAVIS", "ONLY", "HISTORY", "S", "TIER", "EVER"])
C["c07_suh_personal"] = dict(
    segs=[(2060.25, 2063.45), (2069.30, 2080.45), (3047.40, 3049.62), (3798.40, 3818.30)],
    hook=["THE NDAMUKONG SUH", "DEBATE GOT PERSONAL"], music="851",
    look=L("Anton-Regular.ttf", "LilitaOne-Regular.ttf", "box", [5, 150, 105], W, [[219, 39, 119]], [134, 239, 172]),
    kw=["SUH", "D", "QUOTE", "DOWN", "PERSONAL", "THERAPY", "F"])
C["c08_fitz_c_tier"] = dict(
    segs=[(381.40, 397.20), (428.10, 434.40), (438.65, 445.40)],
    hook=["LARRY FITZGERALD", "IN C TIER?!"], music="706",
    look=L("Oswald[wght].ttf", "Poppins-ExtraBold.ttf", "color", [250, 204, 21], K, [[245, 158, 11]], [134, 239, 172]),
    kw=["FITZGERALD", "C", "GREATEST", "ATHLETE", "DUDES", "HOWARD"])
C["c09_joe_alpha"] = dict(
    segs=[(3644.35, 3648.60), (3667.30, 3674.55), (3742.60, 3763.30)],
    hook=["WHY JOE BURROW", "WAS THE ALPHA"],
    look=L("LilitaOne-Regular.ttf", "Poppins-Black.ttf", "box", [126, 34, 206], [253, 224, 71], [[124, 58, 237]], [253, 224, 71]),
    kw=["JOE", "ALPHA", "BURROW", "LSU", "RECEIVERS", "BEST"])
C["c10_ed_reed"] = dict(
    segs=[(783.70, 793.90), (881.72, 897.62), (923.60, 925.95), (927.20, 934.10)],
    hook=["ED REED PLAYED WITH", "AN S ON HIS CHEST"],
    look=L("BebasNeue-Regular.ttf", "Montserrat-ExtraBold.ttf", "color", [22, 163, 74], W, [[22, 163, 74]], [250, 204, 21]),
    kw=["LEGENDARY", "S", "CHEST", "BRICK", "WALL", "YOUNG", "CATS"])
C["c11_lamar_backpacking"] = dict(
    segs=[(2910.80, 2930.40), (2934.05, 2940.00), (2948.28, 2956.05)],
    hook=["LAMAR JACKSON WAS", "BACKPACKING LOUISVILLE"],
    look=L("BebasNeue-Regular.ttf", "Lexend[wght].ttf", "box", [244, 63, 94], W, [[244, 63, 94]], [253, 224, 71]),
    kw=["LAMAR", "BACKPACKING", "MALPRACTICE", "HEISMAN", "SUPERIOR", "1,500"])

C["c12_clowney_f"] = dict(
    segs=[(445.62, 459.10), (499.05, 502.45), (505.35, 523.45)],
    hook=["JADEVEON CLOWNEY", "IN F TIER?!"], music="80",
    look=L("Bangers-Regular.ttf", "Poppins-ExtraBold.ttf", "box", [14, 165, 233], W, [[14, 165, 233]], [253, 186, 116]),
    kw=["CLOWNEY", "F", "FREAK", "MICHIGAN", "B", "BOY", "OUTVOTED", "FUN"])
C["c13_archie_trap"] = dict(
    segs=[(2285.30, 2316.90), (2323.75, 2328.45)],
    hook=["DESMOND vs THE ONLY", "2-TIME HEISMAN WINNER"], music="126",
    look=L("Oswald[wght].ttf", "LilitaOne-Regular.ttf", "color", [190, 18, 60], W, [[249, 115, 22]], [253, 224, 71]),
    kw=["NEVER", "REGGIE", "BO", "DEION", "HATER", "SPIN", "ZONE"])
DROPPED = {"c05_tavon_mixtape", "c06_travis_only_player", "c09_joe_alpha", "c10_ed_reed", "c11_lamar_backpacking"}   # too calm (user, Dec 15)

CAPY = {}       # fixed caption height per clip (face scan); default below

if __name__ == "__main__":
    words = fixed_words()
    os.makedirs("v1", exist_ok=True)
    base = {"edit": "raw", "layout": "movie", "work_dir": "v1", "max_len": 41, "trim_dead": 0, "hook_top": 60, "hook_size": 150,
            "movie_zoom": ZOOM, "movie_top": TOP, "loop": 0.0}
    for n, d in C.items():
        if n in DROPPED:
            continue
        if len(sys.argv) > 1 and n not in sys.argv[1:]:
            continue
        segs = [[a, b, "exact"] for a, b in d["segs"]]
        s = dict(base, name=n, src=SRC, words=words, out=f"out/{n}.mp4", segments=segs,
                 hook_lines=[[x, "white"] for x in d["hook"]], keywords=d["kw"],
                 punch=[{"at": segs[0][0] + 0.3, "fx": True}], sfx=OPEN, emoji_pops=[], look=d["look"],
                 movie_x=movie_x(segs), cap_fixed_y=CAPY.get(n, 1180),
                 music=f"music/{d['music']}.mp3", music_db=-24, duck_ratio=4)   # brief has no music ban -> quiet bed, ducked under speech
        json.dump(s, open(f"v1/{n}.json", "w"), indent=1)
        print(n, round(sum(b - a for a, b, _ in segs), 1), "s")
