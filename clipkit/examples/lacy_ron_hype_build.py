"""Lacy POV hype batch (Dec 11): the Infinite-win fight, Lacy's death + Clix rage, gold-skin fight, chatter 1v1.
Segments are SECTION seconds (section t0 in hd/NAME.json). Same Fortnite session as Ron VOD 2951372661 (Ron = Lacy + 2964 s)."""
import json, sys
W, K = [255, 255, 255], [0, 0, 0]
def L(hf, h1, h2, cf, mode, pal, kw, radius=0.15, stroke=K):
    return {"base": "classic", "hook_font": hf, "hook": [h1, h2], "cap_font": cf, "mode": mode, "palette": pal,
            "kw": kw, "radius": radius, "tilt": 0, "stroke": stroke}
LCAM = [0.0, 0.365, 0.268, 0.635]     # Lacy facecam, left-middle (Infinite gameplay layout)
LGAME = [0.27, 0.08, 0.88, 0.88]      # gameplay between Lacy's cam and the Ron/Clix cams
CAM_ML = [0.0, 0.355, 0.283, 0.645]   # Lacy facecam in the 1v1 map layout
GAME_1V1 = [0.29, 0.06, 0.86, 0.86]
base = {"edit": "raw", "layout": "movie", "work_dir": "v3", "max_len": 41, "trim_dead": 0,
        "hook_top": 70, "movie_top": 320, "cap_below": True, "stack_gap": 116, "loop": 0.0}
OPEN = [{"at_out": 0.0, "id": "931", "vol": 1.2}]
def hit(t, v=0.6): return [{"at": t, "id": "1143", "vol": v, "align": "peak", "dur": 2.0}]
def zoom(t, v=0.55): return [{"at": t, "id": "772", "vol": v, "align": "peak"}]
C, LOOK = {}, {}
C["h1_infinite"] = dict(src="lwin.mp4", words="lwin.words.json", out="out/h1_infinite_win_then_clix_left.mp4",
    stack=[LCAM, LGAME],
    segments=[[41.9, 56.6], [159.9, 163.8], [180.8, 186.5], [188.45, 196.0], [201.45, 209.6]],
    hook_lines=[["THEY WON THE INFINITE", "white"], ["THEN CLIX LEFT THEM", "red"]], hook_emoji="exploding",
    keywords=["WANT", "GOT", "ONE", "INFINITE", "TRIO", "GALAXY", "ALONE", "PAYING", "CLIX", "LOSER", "20"],
    punch=[{"at": 45.2, "fx": True}, {"at": 51.64, "fx": True}, {"at": 161.1, "fx": True}, {"at": 206.04, "fx": True}],
    sfx=OPEN + zoom(45.2) + hit(51.64) + zoom(161.1) + hit(207.18),
    emoji_pops=[{"at": 47.0, "emoji": "fire"}, {"at": 55.0, "emoji": "goat"}, {"at": 185.2, "emoji": "eyes"}, {"at": 207.3, "emoji": "skull"}])
LOOK["h1_infinite"] = L("LilitaOne-Regular.ttf", [[147, 51, 234], W], [W, [6, 182, 212]], "Poppins-ExtraBold.ttf", "box", [[6, 182, 212]], [250, 204, 21], 0.3)
C["h2_rage"] = dict(src="lrage.mp4", words="lrage.words.json", out="out/h2_lacy_died_blamed_clix.mp4",
    stack_at=[[0, 76.0, [LCAM, LGAME]], [76.0, 200, [[0.0, 0.335, 0.268, 0.635]]]],   # game shows a menu / 404 loading screen from 76 s
    segments=[[60.0, 68.6], [71.1, 86.1]],
    hook_lines=[["LACY LOST THE RUN", "white"], ["AND BLAMED CLIX", "red"]], hook_emoji="angry",
    keywords=["DIE", "NO", "CLIX", "HATE", "INFINITE", "LEAVE", "ANNOYING", "PAID", "CODE", "SERIOUS"],
    punch=[{"at": 65.5, "fx": True}, {"at": 66.9, "fx": True}, {"at": 74.68, "fx": True}],
    sfx=OPEN + hit(65.5) + zoom(66.9) + hit(74.68),
    emoji_pops=[{"at": 65.6, "emoji": "scream"}, {"at": 74.8, "emoji": "angry"}, {"at": 84.7, "emoji": "toilet"}])
LOOK["h2_rage"] = L("ArchivoBlack-Regular.ttf", [[220, 38, 38], W], [W, [127, 29, 29]], "Lexend[wght].ttf", "color", [[248, 113, 113]], [254, 240, 138], 0.15)
C["h3_gold"] = dict(src="lgold.mp4", words="lgold.words.json", out="out/h3_they_have_gold_skins.mp4",
    stack=[LCAM, LGAME],
    segments=[[41.6, 54.6], [84.0, 88.5], [102.6, 114.4]],
    hook_lines=[["\"LACY, THEY HAVE", "white"], ["GOLD SKINS!\"", "red"]], hook_emoji="scream",
    keywords=["PETERBOT", "DEAD", "GOLD", "SKINS", "HELP", "100", "KILL", "RUN", "SHIT"],
    punch=[{"at": 46.24, "fx": True}, {"at": 87.44, "fx": True}, {"at": 103.1, "fx": True}, {"at": 105.64, "fx": True}],
    sfx=OPEN + zoom(42.84) + hit(87.44) + hit(103.1) + zoom(105.64),
    emoji_pops=[{"at": 46.4, "emoji": "scream"}, {"at": 103.4, "emoji": "fire"}, {"at": 106.9, "emoji": "goat"}])
LOOK["h3_gold"] = L("Poppins-Black.ttf", [[245, 158, 11], K], [K, [245, 158, 11]], "Montserrat-ExtraBold.ttf", "box", [[217, 119, 6]], [253, 230, 138], 0.25, stroke=W)
C["h4_1v1"] = dict(src="l1v1.mp4", words="l1v1.words.json", out="out/h4_chatter_1v1_lacy.mp4",
    stack=[CAM_ML, GAME_1V1],
    segments=[[127.3, 139.7], [158.5, 165.9], [178.4, 186.8]],
    hook_lines=[["A CHATTER SAID HE COULD", "white"], ["BEAT LACY IN A 1V1", "red"]], hook_emoji="eyes",
    keywords=["LOSING", "RAT", "HP", "ONE", "HIT", "SEVEN", "PLAYERS", "BITCH", "THREE"],
    punch=[{"at": 130.76, "fx": True}, {"at": 160.2, "fx": True}, {"at": 181.66, "fx": True}],
    sfx=OPEN + zoom(130.76) + zoom(160.2) + hit(180.9),
    emoji_pops=[{"at": 136.0, "emoji": "rofl"}, {"at": 164.6, "emoji": "flushed"}, {"at": 181.8, "emoji": "goat"}])
LOOK["h4_1v1"] = L("Montserrat-ExtraBold.ttf", [[37, 99, 235], W], [W, [30, 64, 175]], "LilitaOne-Regular.ttf", "box", [[37, 99, 235]], [125, 211, 252], 0.35)
for n, d in C.items():
    if len(sys.argv) > 1 and n not in sys.argv[1:]:
        continue
    d = dict(d); d["segments"] = [list(s[:2]) + ["exact"] for s in d["segments"]]
    s = dict(base, name=n, **d); s["look"] = LOOK[n]
    json.dump(s, open(f"v3/{n}.json", "w"), indent=1)
    print(n, round(sum(b - a for a, b, *_ in s["segments"]), 1), "s")
