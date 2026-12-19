"""CLASH (House of Highlights) - "Do 4 CFB Experts Agree on The Top 25 Players of All Time?" (ClipFarm brief, Dec 2026).
One 73-min source (work8/src/cfb.mp4, 1920x1080 29.97), transcript work8/tx/cfb.words.json.
The show cuts between two-shots (2 people) and a tier-board graphic with 4 facecams on the sides, so the crop is set per shot:
two-shots at zoom 1.3 (both people in frame), board shots at zoom 1.0 (whole board + all 4 cams) centred on the same line.
Brief rules: positive, brand safe, no swearing, no mocking, CLASH only.
v3 (user, Dec 15: "I'm about to fall asleep"): only the audio spikes (shouts, laughs, crosstalk, "are you serious"),
15-30 s each, plus a rapid-fire montage; heavy sound design + punches/stamps/emoji in the empty band under the picture.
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
       "travis": "Travis", "hunter": "Hunter", "louisville": "Louisville", "lamar": "Lamar", "fitz": "Fitz",
       "pan": "Peyton", "manning": "Manning", "manzel": "Manziel", "Menzel": "Manziel", "ap": "AP", "mariotta": "Mariota",
       "Dion": "Deion", "dion": "Deion", "fitzgerald": "Fitzgerald", "c": "C", "d": "D", "herschel": "Herschel",
       "walker": "Walker", "reggie": "Reggie", "bo": "Bo", "texas": "Texas", "Bruce": "Bush", "Hosman": "Heisman", "draw": "drop",
       "Bates": "Base"}

def fixed_words():
    out = f"{ROOT}/tx/cfb_fixed.words.json"
    ws = json.load(open("tx/cfb.words.json"))
    res = []
    for w in ws:
        t = w["w"].strip(); core = t.rstrip(".,!?"); tail = t[len(core):]
        if core.endswith("'s") and core[:-2] in ("Sue", "sue"):
            core = "Suh's"
        if res and t.startswith("'") and res[-1]["w"].lower() == "y":   # "y" + "'all" -> "y'all"
            res[-1] = dict(res[-1], w="y" + t, e=w["e"]); continue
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
# times are SOURCE seconds. punch: (t, stamp text or None) -> zoom punch + shake + flash + boom; pops: (t, emoji)
C["k1_cam_serious"] = dict(
    segs=[(3348.64, 3354.55), (3376.10, 3385.50)], music="51",
    hook=["Y'ALL CAN'T BE", "HATING ON CAM"],
    look=L("BebasNeue-Regular.ttf", "LilitaOne-Regular.ttf", "color", [29, 78, 216], [253, 224, 71], [[16, 185, 129]], [253, 224, 71]),
    kw=["CAM", "SERIOUS", "HATING", "DRAGGED", "RUSHMORE", "BEST"],
    punch=[(3349.0, "SERIOUS?!"), (3376.3, None), (3384.2, None)], pops=[(3351.2, "exploding"), (3384.6, "goat")], hit=3348.75)
C["k2_fitz_c"] = dict(
    segs=[(381.40, 397.20), (428.10, 434.40)], music="706",
    hook=["LARRY FITZGERALD", "IN C TIER?!"],
    look=L("Oswald[wght].ttf", "Poppins-ExtraBold.ttf", "color", [250, 204, 21], K, [[245, 158, 11]], [134, 239, 172]),
    kw=["GREATEST", "C", "LOOK", "SOLD", "S", "DUDES", "HOWARD"],
    punch=[(385.9, None), (388.0, "A C?!"), (396.3, "S?!"), (432.4, None)], pops=[(390.3, "flushed"), (393.6, "rofl"), (433.2, "skull")], hit=387.95)
C["k3_suh_personal"] = dict(
    segs=[(2060.25, 2063.45), (2072.45, 2077.40), (3801.20, 3818.30)], music="851",
    hook=["THE NDAMUKONG SUH", "DEBATE GOT PERSONAL"],
    look=L("Anton-Regular.ttf", "LilitaOne-Regular.ttf", "box", [5, 150, 105], W, [[219, 39, 119]], [134, 239, 172]),
    kw=["SUH", "D", "QUOTE", "DOWN", "PERSONAL", "THERAPY", "F"],
    punch=[(2061.3, "D?!"), (2062.5, None), (2076.9, None), (3803.0, None), (3811.5, "PERSONAL"), (3817.0, "F!")],
    pops=[(2062.6, "scream"), (2075.2, "eyes"), (3806.5, "rofl"), (3816.0, "skull")], hit=2061.3)
C["k4_tebow_gold"] = dict(
    segs=[(3105.70, 3128.05), (3201.98, 3210.30)], music="136",
    hook=["TEBOW OVER TRAVIS,", "BO AND REGGIE?!"],
    look=L("Anton-Regular.ttf", "Poppins-ExtraBold.ttf", "box", [234, 88, 12], W, [[37, 99, 235]], [250, 204, 21]),
    kw=["TEBOW", "GOLD", "LOCK", "CANNOT", "SCREEN", "80", "DOG"],
    punch=[(3106.6, None), (3113.8, "THE GOLD"), (3117.2, None), (3121.5, "LOCK"), (3204.3, None), (3208.9, "80 YARDS")],
    pops=[(3104.9 + 1.0, "fire"), (3115.0, "eyes"), (3124.4, "goat"), (3207.2, "exploding")], hit=3113.8)
C["k5_ricky_back"] = dict(
    segs=[(1009.60, 1023.45), (1036.80, 1046.75)], music="80",
    hook=["\"I NEED YOU TO HAVE", "MY BACK, DESMOND\""],
    look=L("Bangers-Regular.ttf", "Poppins-Black.ttf", "box", [168, 85, 247], W, [[236, 72, 153]], [253, 230, 138]),
    kw=["BACK", "DESMOND", "RICKY", "S", "FARM", "TRADE", "ALL"],
    punch=[(1011.3, None), (1012.9, "RICKY"), (1017.6, "S?!"), (1022.3, None), (1043.5, "ALL OF IT")],
    pops=[(1016.0, "eyes"), (1020.4, "rofl"), (1044.8, "exploding")], hit=1012.9)
C["k6_zero_agreement"] = dict(                         # rapid-fire montage of the heated reactions
    segs=[(3348.64, 3351.92), (387.85, 389.30), (2060.25, 2063.45), (724.00, 727.40), (544.15, 546.05),
          (548.55, 552.00), (4194.80, 4197.30), (3621.50, 3626.42), (3811.30, 3818.30)], music="78",
    hook=["4 CFB EXPERTS.", "ZERO AGREEMENT."],
    look=L("LilitaOne-Regular.ttf", "Montserrat-ExtraBold.ttf", "box", [220, 38, 38], W, [[124, 58, 237]], [125, 211, 252]),
    kw=["SERIOUS", "C", "D", "GOD", "OOF", "NO", "WOW", "TRIPPING", "PERSONAL", "WOODSON", "F"],
    punch=[(3349.0, "SERIOUS?!"), (388.9, "A C?!"), (2061.3, "D?!"), (726.0, "OOF"), (551.5, "WOW"), (4196.4, "TRIPPING?"),
           (3625.8, None), (3812.5, "PERSONAL")],
    pops=[(3350.6, "exploding"), (2062.6, "scream"), (726.8, "skull"), (545.2, "eyes"), (4196.9, "flushed"), (3624.6, "eyes"), (3816.5, "rofl")],
    hit=3349.0)
C["k7_tebow_goes_down"] = dict(
    segs=[(4314.75, 4329.70), (4276.80, 4288.20)], music="126",
    hook=["DESMOND HOWARD GOT", "THE FINAL S TIER CALL"],
    look=L("Oswald[wght].ttf", "Montserrat-ExtraBold.ttf", "box", [190, 18, 60], W, [[249, 115, 22]], [253, 224, 71]),
    kw=["TEBOW", "DOWN", "SIMPLE", "CAM", "JOE", "TRAVIS", "REAL", "STORY"],
    punch=[(4316.4, None), (4319.2, "TEBOW DOWN"), (4323.3, None), (4276.9, None), (4281.3, None), (4286.3, None)],
    pops=[(4320.8, "exploding"), (4327.0, "eyes"), (4283.5, "fire")], hit=4319.2)
C["k8_desmond_destroyed"] = dict(
    segs=[(2725.05, 2734.40), (2610.70, 2614.55), (2633.00, 2650.30)], music="595",
    hook=["RANKING DESMOND", "WITH DESMOND IN THE ROOM"],
    look=L("Anton-Regular.ttf", "Poppins-Black.ttf", "color", [250, 204, 21], K, [[234, 179, 8]], [244, 114, 182]),
    kw=["DESTROYED", "ARCHIE", "RECUSE", "93", "PUNT", "POSE", "OHIO", "STATE"],
    punch=[(2727.7, None), (2731.1, "DESTROYED"), (2612.8, None), (2636.6, None), (2643.4, "93 YARDS"), (2647.8, "THE POSE")],
    pops=[(2732.6, "scream"), (2613.6, "shush"), (2639.2, "fire"), (2649.0, "goat")], hit=2731.1)

# ---- v4 (user, Dec 15: "controversial moments, controversial opinions"): the hottest ranking takes, opening on the take ----
# xsfx: extra (t, id, vol): 2908 epic impact under the hook, 1093 rewind when the clip jumps back in time
C["c1_peyton_c"] = dict(
    segs=[(1834.00, 1843.30), (1794.62, 1799.40), (1861.14, 1865.02), (1867.15, 1872.56)], music="136",
    hook=["PEYTON MANNING", "IN C TIER?!"],
    look=L("ArchivoBlack-Regular.ttf", "Montserrat-Black.ttf", "box", [37, 99, 235], W, [[234, 88, 12]], [253, 224, 71]),
    kw=["PEYTON", "MANNING", "C", "HALL", "FAME", "BEST", "DROPPING", "FITZ", "SORRY"],
    punch=[(1836.8, "C TIER?!"), (1838.6, None), (1796.5, "HALL OF FAME"), (1864.9, "C"), (1869.0, "DROPPING"), (1871.5, None)],
    pops=[(1837.4, "exploding"), (1797.9, "goat"), (1865.0, "scream"), (1871.8, "skull")], hit=1836.8,
    xsfx=[(1794.62, "1093", 0.6)])
C["c2_deion_bumped"] = dict(
    segs=[(2881.25, 2894.00), (2841.52, 2851.14), (2874.86, 2879.48)], music="78",
    hook=["DEION SANDERS", "BUMPED FROM S TIER?!"],
    look=L("RubikMonoOne-Regular.ttf", "Poppins-Black.ttf", "color", [250, 204, 21], K, [[220, 38, 38]], [253, 224, 71]),
    kw=["PRIME", "BUMPED", "HERSCHEL", "DROP", "DEION", "TOUGH", "S", "ODD", "TRAVIS", "UNICORN"],
    punch=[(2882.4, "BUMPED"), (2885.0, None), (2890.6, "DROP DEION?!"), (2845.0, None), (2848.3, "ODD MAN OUT"), (2877.4, None)],
    pops=[(2883.4, "scream"), (2888.2, "eyes"), (2892.9, "flushed"), (2849.0, "exploding"), (2878.0, "goat")], hit=2882.4,
    xsfx=[(2841.52, "1093", 0.6)])
C["c3_manziel_f"] = dict(
    segs=[(1164.80, 1180.00), (1244.50, 1256.14), (1275.28, 1280.04)], music="80",
    hook=["JOHNNY FOOTBALL:", "F TIER OR A TIER?!"],
    look=L("Bangers-Regular.ttf", "LilitaOne-Regular.ttf", "box", [127, 29, 29], W, [[22, 163, 74]], [253, 224, 71]),
    kw=["MANZIEL", "F", "A", "JOKES", "FUN", "LOVE", "ALABAMA", "C", "D"],
    punch=[(1166.9, "F"), (1167.95, "F!"), (1174.7, "A?!"), (1245.3, None), (1250.2, "F"), (1255.8, "ALABAMA"), (1278.3, "D?!")],
    pops=[(1168.6, "rofl"), (1175.2, "flushed"), (1251.6, "joy"), (1255.9, "fire"), (1279.6, "eyes")], hit=1166.9,
    xsfx=[(1244.50, "2951", 0.5)])
C["c4_clowney_f"] = dict(
    segs=[(445.55, 455.20), (457.88, 460.40), (499.10, 502.32), (518.85, 523.36)], music="595",
    hook=["JADEVEON CLOWNEY", "IN F TIER?!"],
    look=L("Lexend[wght].ttf", "ArchivoBlack-Regular.ttf", "color", [16, 185, 129], K, [[168, 85, 247]], [134, 239, 172]),
    kw=["CLOWNEY", "F", "FREAK", "HIT", "MICHIGAN", "B", "BOY", "THREE", "OUTVOTED"],
    punch=[(446.6, "F"), (448.4, "FREAK"), (450.8, "F!"), (452.6, None), (458.8, "F"), (500.2, "B?"), (519.9, "3 F's")],
    pops=[(447.0, "flushed"), (452.8, "exploding"), (459.2, "skull"), (502.0, "rofl"), (522.9, "eyes")], hit=446.6,
    xsfx=[(499.10, "2951", 0.5)])
C["c5_lamar_malpractice"] = dict(
    segs=[(2948.54, 2962.14), (2969.10, 2972.52), (2983.04, 2988.14)], music="349",
    hook=["LAMAR JACKSON'S DRAFT", "SLIDE WAS MALPRACTICE"],
    look=L("Anton-Regular.ttf", "Montserrat-ExtraBold.ttf", "box", [0, 0, 0], [250, 204, 21], [[220, 38, 38]], [250, 204, 21]),
    kw=["LAMAR", "MALPRACTICE", "SUPERIOR", "UNDERRATED", "FIELD", "A", "WOW", "COLLEGE"],
    punch=[(2949.3, None), (2951.9, "MALPRACTICE"), (2955.6, "SUPERIOR"), (2961.3, "UNDERRATED"), (2971.0, None), (2986.2, "A TIER"), (2987.9, None)],
    pops=[(2952.6, "siren"), (2957.5, "fire"), (2971.8, "goat"), (2987.95, "flushed")], hit=2951.9,
    xsfx=[(2969.10, "1093", 0.5)])
C["c6_s_tier_purge"] = dict(
    segs=[(4094.00, 4100.95), (4088.62, 4092.12), (4111.20, 4114.40), (4129.05, 4135.14)], music="51",
    hook=["THE S TIER PURGE:", "LEGENDS DROPPED TO A"],
    look=L("Oswald[wght].ttf", "Poppins-Black.ttf", "color", [124, 58, 237], W, [[250, 204, 21]], [253, 224, 71]),
    kw=["REGGIE", "BUSH", "BO", "JACKSON", "A", "S", "TEBOW", "TRAV", "HERSCHEL", "DOWN"],
    punch=[(4094.4, "REGGIE & BO"), (4095.7, "TO A"), (4099.3, None), (4091.6, None), (4113.9, "TEBOW TO A"),
           (4132.5, None), (4134.7, "HERSCHEL TO A")],
    pops=[(4096.4, "scream"), (4100.6, "skull"), (4092.0, "eyes"), (4114.1, "exploding"), (4133.3, "flushed")], hit=4095.7,
    xsfx=[(4088.62, "1093", 0.5)])

# ---- v5 (user, Dec 19: "still falling asleep, make them better"): jump cuts on every pause, punch-in zoom on each jump
# cut, and on the tier board the SPEAKER's facecam big next to the REACTOR instead of 4 thumbnails ----
import subprocess
CAMR = {k: [(x0 + 30) / 1920, (y0 + 20) / 1080, (x1 - 30) / 1920, (y0 + 385) / 1080]          # face + mic, no name/tier label
        for k, (x0, y0, x1) in {"joel": (0, 0, 348), "bengal": (0, 540, 348), "desmond": (1572, 0, 1920), "hayes": (1572, 540, 1920)}.items()}
_words = None
def words():
    global _words
    _words = _words or sorted(json.load(open("tx/cfb.words.json")), key=lambda w: w["s"])
    return _words

def env(a, b):
    """10 ms RMS (dB) of the source audio in [a, b]"""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", SRC, "-ac", "1", "-ar", "16000",
                          "-f", "s16le", "-"], capture_output=True).stdout
    x = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    n = len(x) // 160
    return 20 * np.log10(np.sqrt((x[:n * 160].reshape(n, 160) ** 2).mean(1)) + 1e-6)

def jump(segs, gap=0.5, pad=0.15):
    """split each segment at word gaps > gap s, cutting out the pause (pad kept each side) ONLY if the audio there
    is really quiet (no soft word the transcript missed). Returns (pieces, starts of the original segments)."""
    out, heads = [], []
    for a, b in segs:
        e = env(a, b); floor = float(np.percentile(e, 15)); speech = float(np.percentile(e, 80))
        ws = [w for w in words() if a - 0.05 < w["s"] and w["e"] < b + 0.05]
        cur = a; heads.append(len(out))
        for w0, w1 in zip(ws, ws[1:]):
            g0, g1 = w0["e"] + pad, w1["s"] - pad
            if w1["s"] - w0["e"] > gap and g1 - g0 > 0.12 and a < g0 and g1 < b:
                q = e[int((g0 - a) * 100):int((g1 - a) * 100)]
                if len(q) and q.max() < floor + 0.35 * (speech - floor):
                    out.append((cur, round(g0, 3))); cur = round(g1, 3)
        out.append((cur, b))
    return out, heads

def speakers(t0, t1):
    """[(a, b, [speaker panel, reactor panel])] over a board stretch, 0.5 s windows, >= 1 s per choice"""
    import importlib.util
    sp = importlib.util.spec_from_file_location("cams", os.path.join(os.path.dirname(os.path.abspath(__file__)), "clash_cfb_cams.py") if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "clash_cfb_cams.py")) else "/home/user/scan/cams.py"); cm = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(cm)
    ts, m = cm.motion(t0, t1)
    names = list(cm.CAMS)
    if len(ts) < 3:
        return [(t0, t1, None)]
    win = []
    for i in range(0, len(ts), 5):
        w = m[i:i + 5].mean(0); o = np.argsort(w)[::-1]
        win.append([ts[i], o[0], o[1]])
    runs = []
    for t, s0, s1 in win:                                # merge, then absorb runs shorter than 1 s into the previous one
        if runs and runs[-1][1] == s0:
            continue
        runs.append([t, s0, s1])
    runs[0][0] = t0
    keep = [runs[0]]
    for r in runs[1:]:
        if r[0] - keep[-1][0] >= 1.0:
            keep.append(r)
    res = []
    for i, (t, s0, s1) in enumerate(keep):
        u = keep[i + 1][0] if i + 1 < len(keep) else t1
        if u - t > 0.05:
            a_, b_ = sorted([s0, s1])                     # fixed order (left column first): people never swap sides
            pan = [CAMR[names[a_]], CAMR[names[b_]]]
            if res and res[-1][2] == pan:
                res[-1] = (res[-1][0], round(u, 3), pan)        # same two people: no cut
            else:
                res.append((round(t, 3), round(u, 3), pan))
    if res and t1 - res[-1][0] < 1.0 and len(res) > 1:   # no sub-second tail
        res[-2] = (res[-2][0], t1, res[-2][2]); res.pop()
    return res

def movie_x5(pieces, heads):
    rows = []
    for k, (a, b) in enumerate(pieces):
        zf = 1.0 if (k in heads or k % 2 == 0) else 1.12          # punch-in on every jump cut
        for r in movie_x([[a, b, "exact"]]):
            t, u = r[0], r[1]
            if r[4] == BOARD_TOP and u - t > 0.6:                  # tier board -> speaker + reactor cams
                for sa, sb, pan in speakers(t, u):
                    rows.append([sa, sb, 0.5, ZOOM * zf, TOP, pan] if pan else [sa, sb, 0.5, 1.0 * zf, BOARD_TOP])
            else:
                rows.append([t, u, r[2], r[3] * zf, r[4]])
    return rows

def out_t5(pieces, t):
    acc, nxt = 0.0, None
    for a, b in pieces:
        if a <= t <= b:
            return acc + t - a
        if a > t and a - t < 1.5 and (nxt is None or a < nxt[0]):
            nxt = (a, acc)                               # effect fell in a removed pause: fire at the next piece
        acc += b - a
    if nxt:
        return nxt[1]
    raise SystemExit(f"time {t} not inside the clip")

def out_t(segs, t):
    acc = 0.0
    for a, b in segs:
        if a <= t <= b:
            return acc + t - a
        acc += b - a
    raise SystemExit(f"time {t} not inside the segments")

def main5(names):
    fw = fixed_words()
    os.makedirs("v5", exist_ok=True)
    base = {"edit": "raw", "layout": "movie", "work_dir": "v5", "max_len": 41, "trim_dead": 0, "hook_top": 60, "hook_size": 150,
            "movie_zoom": ZOOM, "movie_top": TOP, "side_top": 440, "side_h": 680, "loop": 0.0, "cap_fixed_y": 1180,
            "pop_y": 1470, "pop_dx": 300, "stamp_y": 1460}
    for n in names:
        d = C[n]
        pieces, heads = jump(d["segs"])
        segs = [[a, b, "exact"] for a, b in pieces]
        joins, acc = [], 0.0                              # whoosh only where the ORIGINAL segments meet
        for k, (a, b) in enumerate(pieces):
            if k in heads and k > 0:
                joins.append(acc)
            acc += b - a
        stamps = [t for t, x in d["punch"] if x]
        to = lambda t: round(out_t5(pieces, t), 3)
        sfx = OPEN + [{"at_out": 0.12, "id": "2908", "vol": 0.6}] \
            + [{"at_out": round(max(0.0, j - 0.18), 3), "id": "1492", "vol": 0.55} for j in joins] \
            + [{"at_out": to(d["hit"]), "id": "788", "vol": 0.7, "align": "peak"}] \
            + [{"at_out": to(t), "id": "772", "vol": 0.5} for t in stamps if abs(t - d["hit"]) > 0.4] \
            + [{"at_out": to(t), "id": i, "vol": v} for t, i, v in d.get("xsfx", [])]
        # effects use OUTPUT times here (pauses are gone), so convert punch / pops too
        s = dict(base, name=n, src=SRC, words=fw, out=f"out5/{n}.mp4", segments=segs,
                 hook_lines=[[x, "white"] for x in d["hook"]], keywords=d["kw"],
                 punch=[{"at_out": to(t), "fx": True, **({"text": x} if x else {})} for t, x in d["punch"]],
                 emoji_pops=[{"at_out": to(t), "emoji": e} for t, e in d["pops"]], sfx=sfx, look=d["look"],
                 movie_x=movie_x5(pieces, heads), music=f"music/{d['music']}.mp3", music_db=-20, duck_ratio=4)
        json.dump(s, open(f"v5/{n}.json", "w"), indent=1)
        print(n, round(sum(b - a for a, b in d["segs"]), 1), "->", round(sum(b - a for a, b in pieces), 1), "s,",
              len(pieces) - len(d["segs"]), "jump cuts,", sum(1 for r in s["movie_x"] if len(r) > 5), "cam rows")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "v5":
        main5(sys.argv[2:]); raise SystemExit
    words = fixed_words()
    os.makedirs("v3", exist_ok=True); os.makedirs("v4", exist_ok=True)
    base = {"edit": "raw", "layout": "movie", "work_dir": "v4", "max_len": 41, "trim_dead": 0, "hook_top": 60, "hook_size": 150,
            "movie_zoom": ZOOM, "movie_top": TOP, "loop": 0.0, "cap_fixed_y": 1180,
            "pop_y": 1470, "pop_dx": 300, "stamp_y": 1460}            # stickers + stamps live in the empty band under the picture
    for n, d in C.items():
        if len(sys.argv) > 1 and n not in sys.argv[1:]:
            continue
        segs = [[a, b, "exact"] for a, b in d["segs"]]
        sg = d["segs"]
        for t, _ in d["punch"] + d["pops"]:
            out_t(sg, t)                                     # every effect must sit inside the clip
        joins, acc = [], 0.0
        for a, b in sg[:-1]:
            acc += b - a; joins.append(acc)
        stamps = [t for t, x in d["punch"] if x]
        sfx = OPEN + [{"at_out": round(max(0.0, j - 0.18), 3), "id": "1492", "vol": 0.55} for j in joins] \
            + [{"at": d["hit"], "id": "788", "vol": 0.7, "align": "peak"}]
        if n.startswith("c"):                                # v4: louder sound design
            sfx += [{"at_out": 0.12, "id": "2908", "vol": 0.6}] \
                 + [{"at": t, "id": "772", "vol": 0.5} for t in stamps if abs(t - d["hit"]) > 0.4] \
                 + [{"at": t, "id": i, "vol": v} for t, i, v in d.get("xsfx", [])]
        s = dict(base, name=n, src=SRC, words=words, out=f"out/{n}.mp4", segments=segs,
                 hook_lines=[[x, "white"] for x in d["hook"]], keywords=d["kw"],
                 punch=[{"at": t, "fx": True, **({"text": x} if x else {})} for t, x in d["punch"]],
                 emoji_pops=[{"at": t, "emoji": e} for t, e in d["pops"]], sfx=sfx, look=d["look"],
                 movie_x=movie_x(segs), music=f"music/{d['music']}.mp3", music_db=-22, duck_ratio=4)
        json.dump(s, open(f"v4/{n}.json", "w"), indent=1)
        print(n, round(sum(b - a for a, b, _ in segs), 1), "s")
