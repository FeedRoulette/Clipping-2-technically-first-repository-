"""Stable Ronaldo VOD 2951372661 - batch 2 (gameplay climaxes). Segments are SECTION seconds."""
import json, sys
W, K = [255, 255, 255], [0, 0, 0]
def L(hf, h1, h2, cf, mode, pal, kw, radius=0.15, stroke=K):
    return {"base": "classic", "hook_font": hf, "hook": [h1, h2], "cap_font": cf, "mode": mode, "palette": pal,
            "kw": kw, "radius": radius, "tilt": 0, "stroke": stroke}
RON = [0.0, 0.395, 0.29, 0.665]       # Ron facecam, left-middle
GAME = [0.29, 0.10, 0.84, 0.82]       # gameplay between the two cams
LACY = [0.84, 0.43, 1.0, 0.635]       # Lacy cam, right
base = {"edit": "raw", "layout": "movie", "work_dir": "v2", "max_len": 43, "trim_dead": 0,
        "hook_top": 70, "movie_top": 320, "cap_below": True, "stack_gap": 116, "loop": 0.0}
OPEN = [{"at_out": 0.0, "id": "931", "vol": 1.2}]
def hit(t, v=0.6): return [{"at": t, "id": "1143", "vol": v, "align": "peak", "dur": 2.0}]
def zoom(t, v=0.55): return [{"at": t, "id": "772", "vol": v, "align": "peak"}]
C, LOOK = {}, {}
C["n1_win"] = dict(src="win.mp4", words="win.words.json", out="out/n1_won_then_clix_left.mp4", stack=[RON, GAME],
    segments=[[43.36, 47.6], [51.3, 53.7], [55.61, 57.9], [59.7, 61.6], [63.66, 78.2], [82.04, 90.76], [186.64, 191.42], [195.12, 196.7]],
    hook_lines=[["THEY WON THE INFINITE", "white"], ["THEN CLIX LEFT...", "red"]], hook_emoji="exploding",
    keywords=["GALAXY", "INFINITE", "LOOT", "100", "ALONE", "PAYING", "LOSER", "20", "MINUTES", "NEVER", "FNCS"],
    punch=[{"at": 44.7, "fx": True}, {"at": 89.5, "fx": True}], sfx=OPEN + hit(44.7) + zoom(67.2) + hit(89.5),
    emoji_pops=[{"at": 46.0, "emoji": "exploding"}, {"at": 77.9, "emoji": "eyes"}, {"at": 90.0, "emoji": "skull"}])
LOOK["n1_win"] = L("LilitaOne-Regular.ttf", [[88, 28, 135], W], [[34, 211, 238], K], "Poppins-Black.ttf", "box", [[88, 28, 135]], [34, 211, 238], 0.3)
C["n2_clutch"] = dict(src="runend.mp4", words="runend.words.json", out="out/n2_vs_gold_skin_pros.mp4", stack=[RON, GAME],
    segments=[[33.88, 40.66], [45.37, 53.03], [66.32, 70.4], [93.6, 99.15], [256.68, 272.81]],
    hook_lines=[["\"I'M DEAD I'M DEAD\"", "white"], ["VS GOLD-SKIN PROS", "red"]], hook_emoji="scream",
    keywords=["DEAD", "MATS", "END", "ROAD", "PRO", "PLAYERS", "GOLD", "SCARED", "KNOCKED", "BOTH", "NEVER", "FAILS"],
    punch=[{"at": 69.0, "fx": True}, {"at": 262.4, "fx": True}, {"at": 266.1, "fx": True}], sfx=OPEN + zoom(69.0) + hit(262.4) + hit(266.1),
    emoji_pops=[{"at": 36.0, "emoji": "scream"}, {"at": 117.4, "emoji": "flushed"}, {"at": 269.5, "emoji": "fire"}])
LOOK["n2_clutch"] = L("Anton-Regular.ttf", [K, [163, 230, 53]], [[163, 230, 53], K], "Montserrat-Black.ttf", "color", [[163, 230, 53]], W, 0.1)
C["n3_1v3"] = dict(movie_top=360, src="runend.mp4", words="runend.words.json", out="out/n3_lacy_1v3_for_the_run.mp4", stack=[RON, GAME],
    segments=[[474.74, 481.94], [483.56, 489.4], [531.15, 541.39], [547.51, 556.59]],
    hook_lines=[["LACY ALONE VS A TRIO", "white"], ["TO SAVE THE RUN", "red"]], hook_emoji="eyes",
    keywords=["UNLUCKY", "ALONE", "BELIEVE", "ROBBING", "ALIVE", "ELIMINATED", "TRIO", "DRAKE", "OVO", "CHAIN", "FALLEN", "ALMOST"],
    punch=[{"at": 476.22, "fx": True}, {"at": 484.9, "fx": True}, {"at": 548.6, "fx": True}], sfx=OPEN + zoom(476.22) + zoom(484.9) + hit(548.6),
    emoji_pops=[{"at": 479.0, "emoji": "fire"}, {"at": 489.0, "emoji": "eyes"}, {"at": 549.0, "emoji": "skull"}])
LOOK["n3_1v3"] = L("BebasNeue-Regular.ttf", [[234, 88, 12], W], [W, K], "Oswald[wght].ttf", "box", [[234, 88, 12]], [254, 240, 138], 0.12)
C["n4_peter"] = dict(src="peter.mp4", words="peter.words.json", out="out/n4_peterbot_on_you.mp4", stack=[RON, GAME],
    segments=[[12.42, 16.74], [22.85, 37.78], [40.1, 45.2], [48.4, 53.71], [55.4, 59.32]],
    hook_lines=[["\"YOU HAVE PETERBOT", "white"], ["ON YOU\"", "red"]], hook_emoji="scream",
    keywords=["HELP", "PETERBOT", "DEAD", "GOLD", "SKINS", "KILL", "NICE", "LURKING", "TWO", "CLIX"],
    punch=[{"at": 25.84, "fx": True}, {"at": 48.64, "fx": True}], sfx=OPEN + zoom(25.84) + hit(48.64) + hit(52.8),
    emoji_pops=[{"at": 29.4, "emoji": "scream"}, {"at": 49.5, "emoji": "fire"}, {"at": 58.0, "emoji": "goat"}])
LOOK["n4_peter"] = L("ArchivoBlack-Regular.ttf", [[250, 204, 21], K], [K, [250, 204, 21]], "Montserrat-ExtraBold.ttf", "box", [[202, 138, 4]], W, 0.15)
C["n5_bet"] = dict(src="bet.mp4", words="bet.words.json", out="out/n5_lacy_bet_100_subs.mp4",
    stack_at=[[0, 262, [RON, GAME]], [262, 400, [RON, LACY]]],
    segments=[[265.95, 273.47], [125.47, 131.54], [147.6, 156.06], [273.68, 290.68]],
    hook_lines=[["LACY BET 100 GIFTED SUBS", "white"], ["THEN THEY LOST", "red"]], hook_emoji="skull",
    keywords=["FALLEN", "SERVERS", "LOSE", "HUNDRED", "SUBS", "OVER", "WATCH", "PROMISES", "FULFILL"],
    punch=[{"at": 267.0, "fx": True}, {"at": 289.2, "fx": True}], sfx=OPEN + hit(267.0) + zoom(130.6) + zoom(289.2),
    emoji_pops=[{"at": 130.8, "emoji": "flushed"}, {"at": 155.0, "emoji": "smirk"}, {"at": 289.6, "emoji": "skull"}])
LOOK["n5_bet"] = L("Montserrat-Black.ttf", [[145, 70, 255], W], [W, [145, 70, 255]], "Lexend[wght].ttf", "box", [[145, 70, 255]], [253, 224, 71], 0.25)
C["n6_quit"] = dict(src="almost.mp4", words="almost.words.json", out="out/n6_almost_then_quit.mp4",
    stack_at=[[0, 42.8, [RON, GAME]], [42.8, 200, [RON, LACY]]],
    segments=[[30.07, 31.0], [33.98, 58.05], [65.9, 75.11]],
    hook_lines=[["ONE LOSS TOO MANY", "white"], ["RON TAPPED OUT", "red"]], hook_emoji="skull",
    keywords=["ALMOST", "FALLEN", "PLAN", "BREAK", "INFINITE", "TIME", "RESET", "TIRED", "SOLO"],
    punch=[{"at": 30.28, "fx": True}, {"at": 40.0, "fx": True}, {"at": 55.5, "fx": True}], sfx=OPEN + hit(30.28) + hit(40.0) + zoom(55.5),
    emoji_pops=[{"at": 40.3, "emoji": "skull"}, {"at": 57.0, "emoji": "joy"}, {"at": 74.3, "emoji": "eyes"}])
LOOK["n6_quit"] = L("Oswald[wght].ttf", [[15, 118, 110], W], [W, [15, 118, 110]], "Poppins-ExtraBold.ttf", "color", [[45, 212, 191]], W, 0.2)
C["n7_olivia"] = dict(src="olivia.mp4", words="olivia.words.json", out="out/n7_olivia_rodrigo_dm.mp4", stack=[RON, LACY],
    segments=[[13.16, 22.4], [39.31, 46.09], [108.33, 124.49], [130.42, 135.82]],
    hook_lines=[["THEY SHOT THEIR SHOT", "white"], ["AT OLIVIA RODRIGO", "red"]], hook_emoji="flushed",
    keywords=["GRIFF", "OLIVIA", "RODRIGO", "MANAGER", "CONCERT", "SOLD", "TICKETS", "SONG", "FIVE", "MEET"],
    punch=[{"at": 110.32, "fx": True}, {"at": 134.9, "fx": True}], sfx=OPEN + zoom(40.96) + hit(110.32) + zoom(134.9),
    emoji_pops=[{"at": 21.0, "emoji": "eyes"}, {"at": 111.0, "emoji": "flushed"}, {"at": 135.0, "emoji": "joy"}])
LOOK["n7_olivia"] = L("Poppins-Black.ttf", [[244, 114, 182], W], [W, [190, 24, 93]], "LilitaOne-Regular.ttf", "box", [[219, 39, 119]], [253, 230, 138], 0.35)
for n, d in C.items():
    if len(sys.argv) > 1 and n not in sys.argv[1:]:
        continue
    d = dict(d); d["segments"] = [list(s[:2]) + ["exact"] for s in d["segments"]]
    s = dict(base, name=n, **d); s["look"] = LOOK[n]
    json.dump(s, open(f"v2/{n}.json", "w"), indent=1)
    print(n, round(sum(b - a for a, b, *_ in s["segments"]), 1), "s")
