"""Lacy batch 2 specs. Segments are SECTION seconds (section t0 in hd/NAME.json)."""
import json, sys
LOOK = {"base": "classic", "hook_font": "RubikMonoOne-Regular.ttf",
        "hook": [[[255, 255, 255], [200, 22, 36]], [[200, 22, 36], [255, 255, 255]]],
        "cap_font": "Lexend[wght].ttf", "mode": "box", "palette": [[214, 30, 46]], "kw": [255, 214, 70],
        "radius": 0.15, "tilt": 0}
CAM_TL = [0.0, 0.0, 0.31, 0.31]          # Lacy facecam, top-left (Discord / lobby layout)
CAM_ML = [0.0, 0.36, 0.28, 0.64]         # Lacy facecam, left-middle (1v1 gameplay layout)
base = {"edit": "raw", "layout": "movie", "look": LOOK, "work_dir": "v2", "max_len": 41, "trim_dead": 0,
        "hook_top": 150, "movie_top": 400, "cap_below": True, "stack_gap": 150, "loop": 0.0}
OPEN = [{"at_out": 0.02, "id": "2951", "vol": 0.45, "align": "peak", "dur": 1.5}]
def hit(t, v=0.6): return [{"at": t, "id": "1143", "vol": v, "align": "peak", "dur": 2.0}]
def zoom(t, v=0.55): return [{"at": t, "id": "772", "vol": v, "align": "peak"}]
C = {}
C["c1_cheeser"] = dict(src="cheeser.mp4", words="cheeser.words.json", out="out/c1_fan_beat_lacy_monitor.mp4",
    stack=[CAM_ML, [0.29, 0.15, 0.85, 0.74]],
    segments=[[135.22, 137.0, "exact"], [18.89, 31.86, "exact"], [124.35, 128.6, "exact"], [137.0, 142.34, "exact"]],
    hook_lines=[["A FAN BEAT LACY", "white"], ["FOR A $300 MONITOR", "red"]], hook_emoji="skull",
    keywords=["CHEESER", "MONITOR", "240", "WORLD", "RESETS", "BEAT"],
    punch=[{"at": 135.74, "fx": True}], sfx=OPEN + zoom(135.74) + hit(141.04),
    emoji_pops=[{"at": 22.0, "emoji": "rofl"}, {"at": 141.1, "emoji": "angry"}])
C["c2_printer"] = dict(src="printer.mp4", words="printer.words.json", out="out/c2_2000_dollar_printer.mp4",
    stack=[CAM_TL, [0.20, 0.22, 0.74, 0.76]],
    segments=[[26.04, 28.95, "exact"], [30.7, 36.36, "exact"], [49.41, 66.88, "exact"], [238.66, 242.78, "exact"]],
    hook_lines=[["HE ASKED LACY FOR A", "white"], ["$2,000 3D PRINTER", "red"]], hook_emoji="skull",
    keywords=["$2,000", "CHARITY", "CHROME", "HEARTS", "300", "BEANS", "RICH", "CHANCE", "3D", "PRINTER"],
    punch=[{"at": 26.56, "fx": True}, {"at": 241.76, "fx": True}], sfx=OPEN + zoom(26.56) + hit(65.0) + zoom(241.76),
    emoji_pops=[{"at": 35.2, "emoji": "skull"}, {"at": 242.2, "emoji": "rofl"}])

C["c3_nub"] = dict(src="nub.mp4", words="nub.words.json", out="out/c3_girlfriend_exposed_him.mp4",
    stack=[CAM_TL, [0.30, 0.15, 0.95, 0.85]],
    segments=[[8.91, 15.66, "exact"], [99.06, 112.33, "exact"], [127.65, 138.28, "exact"]],
    hook_lines=[["HIS GIRLFRIEND", "white"], ["EXPOSED HIM ON STREAM", "red"]], hook_emoji="skull",
    keywords=["HAND", "CHRISTMAS", "STUB", "LIED", "NEVER", "GOD", "RIGHT"],
    punch=[{"at": 111.54, "fx": True}, {"at": 135.62, "fx": True}], sfx=OPEN + zoom(111.54) + hit(135.62),
    emoji_pops=[{"at": 13.9, "emoji": "flushed"}, {"at": 130.0, "emoji": "skull"}, {"at": 137.6, "emoji": "rofl"}])
C["c4_clix"] = dict(src="clix.mp4", words="clix.words.json", out="out/c4_im_not_clix.mp4",
    stack_at=[[0, 100, [CAM_TL, [0.47, 0.25, 0.73, 0.53]]], [100, 300, [CAM_TL, [0.32, 0.15, 0.87, 0.78]]]],
    segments=[[7.8, 10.6, "exact"], [13.6, 21.5, "exact"], [23.3, 31.2, "exact"], [160.33, 163.61, "exact"], [203.94, 209.8, "exact"], [216.47, 218.33, "exact"]],
    hook_lines=[["HE SAID HE BEAT CLIX", "white"], ["SO LACY 1V1'D HIM", "red"]], hook_emoji="eyes",
    keywords=["CLIX", "1V1", "KILL", "NEWS", "WALL", "LEVELS", "BETTER"],
    punch=[{"at": 29.46, "fx": True}, {"at": 161.38, "fx": True}], sfx=OPEN + zoom(29.46) + hit(161.38) + zoom(208.26),
    emoji_pops=[{"at": 29.7, "emoji": "smirk"}, {"at": 218.0, "emoji": "goat"}])
C["c5_drew"] = dict(src="drew.mp4", words="drew.words.json", out="out/c5_date_with_drew.mp4",
    stack_at=[[0, 150, [CAM_TL, [0.25, 0.12, 0.85, 0.75]]], [150, 400, [CAM_TL]]],
    segments=[[41.62, 48.92, "exact"], [53.91, 68.36, "exact"], [253.06, 258.4, "exact"], [335.96, 340.81, "exact"]],
    hook_lines=[["SHE ASKED LACY FOR", "white"], ["A DATE WITH DREW", "red"]], hook_emoji="flushed",
    keywords=["CREEP", "DATE", "DREW", "WISH", "BUDGET", "HEARTS", "GIRL"],
    punch=[{"at": 47.68, "fx": True}, {"at": 63.96, "fx": True}], sfx=OPEN + zoom(47.68) + hit(63.96),
    emoji_pops=[{"at": 48.3, "emoji": "flushed"}, {"at": 64.5, "emoji": "skull"}, {"at": 257.6, "emoji": "joy"}])
C["c6_quiz"] = dict(src="quiz.mp4", words="quiz.words.json", out="out/c6_trivia_run.mp4",
    stack=[[0.0, 0.0, 0.27, 0.27], [0.30, 0.20, 0.70, 0.50]],
    segments=[[27.28, 31.34, "exact"], [36.5, 38.66, "exact"], [42.26, 45.94, "exact"], [139.76, 148.52, "exact"], [156.61, 163.59, "exact"], [201.21, 206.01, "exact"]],
    hook_lines=[["LACY TRIED A", "white"], ["TRIVIA GAME...", "red"]], hook_emoji="skull",
    keywords=["MUFFINS", "PICKLE", "BREAD", "UNITED", "STATES", "ROCK", "PENGUIN", "SEAL", "ALBINO", "THUGS", "MORON", "DUMB"],
    punch=[{"at": 145.64, "fx": True}, {"at": 203.96, "fx": True}], sfx=OPEN + zoom(36.48) + zoom(145.64) + hit(204.2),
    emoji_pops=[{"at": 37.3, "emoji": "rofl"}, {"at": 62.6, "emoji": "skull"}, {"at": 162.5, "emoji": "joy"}])
C["c7_backpack"] = dict(src="backpack.mp4", words="backpack.words.json", out="out/c7_110k_backpack.mp4",
    stack=[[0.0, 0.0, 0.27, 0.27], [0.34, 0.25, 0.66, 0.60]],
    segments=[[15.9, 19.8, "exact"], [23.5, 29.17, "exact"], [33.5, 51.17, "exact"], [63.6, 69.67, "exact"]],
    hook_lines=[["WHY LACY CARRIED", "white"], ["$110,000 IN A BACKPACK", "red"]], hook_emoji="eyes",
    keywords=["BACKPACK", "CRIME", "GROWN", "HUNDRED", "THOUSAND", "CASH", "100K", "MONEY", "DUFFEL", "EASIER"],
    punch=[{"at": 38.02, "fx": True}], sfx=OPEN + hit(38.02) + zoom(66.0),
    emoji_pops=[{"at": 26.0, "emoji": "eyes"}, {"at": 40.2, "emoji": "exploding"}])
C["c8_fat"] = dict(src="fat.mp4", words="fat.words.json", out="out/c8_call_me_fat.mp4",
    movie_x=[[0, 100, 0.56, 1.3]],
    segments=[[8.5, 31.61, "exact"]],
    hook_lines=[["THEY TRIED TO MAKE", "white"], ["LACY BREAK HIS DIET", "red"]], hook_emoji="angry",
    keywords=["MUKBANG", "DISCIPLINE", "SPIT", "FAT", "BULLY", "EAT", "YOUTUBE"],
    punch=[{"at": 20.2, "text": "FAT", "fx": True}, {"at": 23.84, "fx": True}], sfx=OPEN + zoom(20.2) + hit(23.84),
    emoji_pops=[{"at": 24.3, "emoji": "angry"}, {"at": 31.0, "emoji": "rofl"}])
C["c9_spoiled"] = dict(src="spoiled.mp4", words="spoiled.words.json", out="out/c9_kids_so_spoiled.mp4",
    movie_x=[[0, 200, 0.5, 1.25]],
    segments=[[31.0, 36.3, "exact"], [44.8, 56.1, "exact"], [59.3, 62.4, "exact"], [79.8, 87.4, "exact"]],
    hook_lines=[["HE BOUGHT A FAN A", "white"], ["$300 HEADSET...", "red"]], hook_emoji="skull",
    keywords=["250", "HEADSET", "FREE", "ATTITUDE", "UNGRATEFULNESS", "300", "SPOILED", "JUMPING"],
    punch=[{"at": 60.58, "text": "$300", "fx": True}, {"at": 86.44, "fx": True}], sfx=OPEN + hit(60.58) + zoom(86.44),
    emoji_pops=[{"at": 35.8, "emoji": "skull"}, {"at": 81.3, "emoji": "angry"}])
for n, d in C.items():
    if len(sys.argv) > 1 and n not in sys.argv[1:]:
        continue
    s = dict(base, name=n, **d)
    json.dump(s, open(f"v2/{n}.json", "w"), indent=1)
    print(n, round(sum(b - a for a, b, *_ in s["segments"]), 1), "s")
