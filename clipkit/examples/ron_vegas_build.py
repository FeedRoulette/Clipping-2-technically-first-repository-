"""Stable Ronaldo 'BACK FROM VEGAS' (VOD 2951372661) specs. Segments are SECTION seconds.
looks.mp4 = looks2+looks3(+40.004)+looks4(+70.018); fan.mp4 = drake2 + jacket(+70.011)."""
import json, sys
W, K = [255, 255, 255], [0, 0, 0]
def L(hf, h1, h2, cf, mode, pal, kw, radius=0.15, stroke=K):
    return {"base": "classic", "hook_font": hf, "hook": [h1, h2], "cap_font": cf, "mode": mode, "palette": pal,
            "kw": kw, "radius": radius, "tilt": 0, "stroke": stroke}
RON_G = [0.0, 0.385, 0.29, 0.665]     # Ron facecam, left-middle (in-game / locker / shop)
RON_L = [0.0, 0.03, 0.25, 0.27]       # Ron facecam, top-left (purple lobby)
LACY = [0.84, 0.43, 1.0, 0.635]       # Lacy cam, right
CLIX = [0.81, 0.43, 1.0, 0.645]       # Clix cam, right
base = {"edit": "raw", "layout": "movie", "work_dir": "v2", "max_len": 42, "trim_dead": 0,
        "hook_top": 70, "movie_top": 320, "cap_below": True, "stack_gap": 116, "loop": 0.0}
OPEN = [{"at_out": 0.0, "id": "931", "vol": 1.2}]
def hit(t, v=0.6): return [{"at": t, "id": "1143", "vol": v, "align": "peak", "dur": 2.0}]
def zoom(t, v=0.55): return [{"at": t, "id": "772", "vol": v, "align": "peak"}]
C, LOOK = {}, {}
C["r1_jacket"] = dict(movie_top=360, src="jacket.mp4", words="jacket.words.json", out="out/r1_drake_jacket_stuck.mp4",
    stack=[RON_G, CLIX],
    segments=[[143.84, 151.94, "exact"], [21.0, 28.48, "exact"], [54.31, 66.1, "exact"],
              [157.04, 166.5, "exact"], [228.54, 231.09, "exact"]],
    hook_lines=[["HE TRIED TO DRESS", "white"], ["LIKE DRAKE IRL...", "red"]], hook_emoji="skull",
    keywords=["STUCK", "BROKE", "PUFFER", "DRAKE", "COLOGNE", "INSIDE", "ALCOHOL", "RAGING", "VEGAS", "IDIOT", "ZIPPED"],
    punch=[{"at": 147.6, "fx": True}, {"at": 64.6, "fx": True}], sfx=OPEN + hit(147.6) + zoom(64.6) + zoom(159.4),
    emoji_pops=[{"at": 149.0, "emoji": "scream"}, {"at": 64.8, "emoji": "flushed"}, {"at": 160.0, "emoji": "beer"}, {"at": 230.0, "emoji": "skull"}])
LOOK["r1_jacket"] = L("Bangers-Regular.ttf", [W, [225, 29, 72]], [[255, 214, 0], K], "Poppins-Black.ttf", "box", [[225, 29, 72]], [255, 214, 0], 0.3)
C["r2_ovo"] = dict(src="ovo.mp4", words="ovo.words.json", out="out/r2_clix_gifted_drake_bundle.mp4",
    stack=[RON_G, [0.28, 0.09, 0.94, 0.91]],
    segments=[[92.1, 102.2, "exact"], [4.25, 18.26, "exact"], [19.28, 20.2, "exact"], [34.43, 44.14, "exact"]],
    hook_lines=[["CLIX GIFTED HIM", "white"], ["THE WHOLE DRAKE BUNDLE", "red"]], hook_emoji="exploding",
    keywords=["GIFT", "GIFTED", "WHOLE", "FREE", "HOUSE", "OVO", "CHAIN", "DRIZZY", "SIXTH", "GOD"],
    punch=[{"at": 95.0, "fx": True}, {"at": 36.0, "fx": True}], sfx=OPEN + hit(95.0) + zoom(36.0),
    emoji_pops=[{"at": 96.0, "emoji": "exploding"}, {"at": 14.6, "emoji": "party"}, {"at": 41.3, "emoji": "goat"}])
LOOK["r2_ovo"] = L("Oswald[wght].ttf", [K, [212, 175, 55]], [[212, 175, 55], K], "Oswald[wght].ttf", "color", [[212, 175, 55]], W, 0.1)
C["r3_slut"] = dict(src="slut.mp4", words="slut.words.json", out="out/r3_lacy_flipped_it.mp4",
    stack=[RON_L, LACY],
    segments=[[19.7, 39.83, "exact"], [52.1, 64.05, "exact"], [67.5, 73.98, "exact"]],
    hook_lines=[["HE CALLED LACY A SLUT", "white"], ["LACY FLIPPED IT", "red"]], hook_emoji="skull",
    keywords=["SLUT", "MARLON", "CLIX", "JEALOUS", "TRADED", "ALONE", "REVERSE", "BROADLAWN", "CHIN"],
    punch=[{"at": 21.96, "fx": True}, {"at": 54.36, "fx": True}], sfx=OPEN + zoom(21.96) + hit(54.36) + zoom(72.96),
    emoji_pops=[{"at": 22.4, "emoji": "flushed"}, {"at": 54.8, "emoji": "skull"}, {"at": 73.0, "emoji": "rofl"}])
LOOK["r3_slut"] = L("Anton-Regular.ttf", [[236, 72, 153], W], [W, [13, 148, 136]], "ArchivoBlack-Regular.ttf", "box", [[13, 148, 136]], [249, 168, 212], 0.15)
C["r4_looks"] = dict(src="looks.mp4", words="looks.words.json", out="out/r4_uncomfortable_to_stare_at.mp4",
    stack_at=[[0, 40, [RON_L, LACY]], [40, 200, [RON_G, LACY]]],
    segments=[[53.11, 63.26, "exact"], [12.99, 28.59, "exact"], [72.88, 74.6, "exact"], [82.89, 88.0, "exact"], [100.38, 102.31, "exact"]],
    hook_lines=[["LACY HYPED HIS LOOKS", "white"], ["HE ROASTED LACY'S", "red"]], hook_emoji="skull",
    keywords=["UGLY", "UNCOMFORTABLE", "STARE", "HANDSOME", "GREATEST", "LOOKING", "HUMAN", "POTATO", "BOWLING", "BALL", "CUTE"],
    punch=[{"at": 56.52, "fx": True}, {"at": 86.0, "fx": True}], sfx=OPEN + hit(56.52) + zoom(86.0),
    emoji_pops=[{"at": 57.2, "emoji": "skull"}, {"at": 20.8, "emoji": "goat"}, {"at": 86.6, "emoji": "rofl"}])
LOOK["r4_looks"] = L("LilitaOne-Regular.ttf", [[124, 58, 237], W], [W, [251, 146, 60]], "Lexend[wght].ttf", "color", [[167, 139, 250]], [253, 186, 116], 0.35)
C["r5_fan"] = dict(src="fan.mp4", words="fan.words.json", out="out/r5_drake_father_figure.mp4",
    stack_at=[[0, 70, [RON_G, [0.22, 0.2, 0.82, 0.92]]], [70, 500, [[0.05, 0.395, 0.26, 0.665]]]],
    segments=[[24.15, 34.95, "exact"], [40.7, 47.81, "exact"], [363.38, 371.21, "exact"], [373.8, 385.0, "exact"]],
    hook_lines=[["HE SAYS DRAKE IS", "white"], ["HIS FATHER FIGURE", "red"]], hook_emoji="cry",
    keywords=["DAD", "FATHER", "FIGURE", "HOOKAH", "DRAKE", "MEETING", "DAY", "ONES", "MOM", "KITCHEN", "OVO", "CHAIN"],
    punch=[{"at": 33.36, "fx": True}, {"at": 367.3, "fx": True}], sfx=OPEN + zoom(33.36) + hit(367.3),
    emoji_pops=[{"at": 34.0, "emoji": "cry"}, {"at": 46.5, "emoji": "smirk"}, {"at": 370.0, "emoji": "skull"}, {"at": 378.0, "emoji": "party"}])
LOOK["r5_fan"] = L("BebasNeue-Regular.ttf", [[15, 23, 42], W], [[96, 165, 250], K], "Montserrat-ExtraBold.ttf", "box", [[30, 64, 175]], [250, 204, 21], 0.2)
for n, d in C.items():
    if len(sys.argv) > 1 and n not in sys.argv[1:]:
        continue
    s = dict(base, name=n, **d); s["look"] = LOOK[n]
    json.dump(s, open(f"v2/{n}.json", "w"), indent=1)
    print(n, round(sum(b - a for a, b, *_ in s["segments"]), 1), "s")
