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
OPEN = [{"at_out": 0.0, "id": "931", "vol": 1.2}]          # user: a small bell ding on the first frame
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
    stack_at=[[0, 100, [CAM_TL, [0.47, 0.14, 0.73, 0.47]]], [100, 300, [CAM_TL, [0.32, 0.15, 0.87, 0.78]]]],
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
C["c8_fat"] = dict(src="chris.mp4", words="chris.words.json", out="out/c8_call_me_fat.mp4",
    movie_x=[[0, 400, 0.56, 1.3]],
    segments=[[198.48, 225.41, "exact"]],
    hook_lines=[["THEY TRIED TO MAKE", "white"], ["LACY BREAK HIS DIET", "red"]], hook_emoji="angry",
    keywords=["MUKBANG", "DISCIPLINE", "SPIT", "FAT", "BULLY", "EAT", "YOUTUBE", "DEMONETIZED"],
    punch=[{"at": 210.2, "text": "FAT", "fx": True}, {"at": 221.34, "fx": True}], sfx=OPEN + zoom(210.2) + hit(221.34),
    emoji_pops=[{"at": 214.3, "emoji": "angry"}, {"at": 224.0, "emoji": "rofl"}])
C["c9_spoiled"] = dict(src="frank.mp4", words="frank.words.json", out="out/c9_kids_so_spoiled.mp4",
    stack_at=[[0, 50, [CAM_TL, [0.30, 0.15, 0.90, 0.80]]], [50, 400, None]], movie_x=[[0, 400, 0.5, 1.25]],
    segments=[[20.8, 24.6, "exact"], [31.6, 41.66, "exact"], [51.9, 58.01, "exact"], [88.83, 97.2, "exact"], [119.67, 128.5, "exact"]],
    hook_lines=[["LACY BOUGHT THIS KID", "white"], ["A $300 HEADSET...", "red"]], hook_emoji="skull",
    keywords=["FRIED", "10K", "FORTNITE", "FREE", "ATTITUDE", "UNGRATEFULNESS", "SPOILED", "$300", "JUMPING"],
    punch=[{"at": 56.68, "fx": True}, {"at": 94.66, "fx": True}], sfx=OPEN + hit(56.68) + zoom(94.66) + zoom(121.3),
    emoji_pops=[{"at": 57.4, "emoji": "skull"}, {"at": 96.0, "emoji": "angry"}, {"at": 127.0, "emoji": "rofl"}])
C["c10_raid"] = dict(src="raid.mp4", words="raid.words.json", out="out/c10_raid_over_girlfriend.mp4",
    stack=[CAM_TL, [0.30, 0.15, 0.95, 0.92]],
    segments=[[178.5, 186.46, "exact"], [22.0, 27.41, "exact"], [104.88, 118.44, "exact"], [138.47, 142.3, "exact"], [186.46, 192.97, "exact"]],
    hook_lines=[["HE PICKED A RAID OVER", "white"], ["HIS GIRLFRIEND'S GIFT", "red"]], hook_emoji="skull",
    keywords=["RAID", "GIRLFRIEND", "300", "SEPHORA", "$600", "50", "SUBS", "PIECE", "CHRISTMASES"],
    punch=[{"at": 182.4, "fx": True}, {"at": 185.02, "fx": True}], sfx=OPEN + zoom(182.4) + hit(185.02),
    emoji_pops=[{"at": 185.4, "emoji": "skull"}, {"at": 141.0, "emoji": "joy"}, {"at": 189.8, "emoji": "rofl"}])
C["c11_chris"] = dict(src="chris.mp4", words="chris.words.json", out="out/c11_third_monitor.mp4",
    stack_at=[[0, 35, [CAM_ML, [0.29, 0.15, 0.85, 0.74]]], [35, 60, [CAM_ML, [0.29, 0.20, 0.85, 0.80]]],
              [60, 400, [CAM_ML, [0.28, 0.08, 0.78, 0.60]]]],
    segments=[[23.75, 28.42, "exact"], [39.2, 44.84, "exact"], [90.2, 103.2, "exact"], [263.3, 269.26, "exact"], [316.9, 321.76, "exact"]],
    hook_lines=[["HE MADE LACY BUY HIM", "white"], ["A THIRD MONITOR", "red"]], hook_emoji="skull",
    keywords=["SHOPPING", "CREDIT", "CARD", "TIMED", "THIRD", "MONITOR", "NEED", "BEAT", "$300", "FREE", "LICK"],
    punch=[{"at": 92.3, "fx": True}, {"at": 264.58, "text": "$300", "fx": True}], sfx=OPEN + zoom(27.58) + hit(92.3) + zoom(264.58),
    emoji_pops=[{"at": 28.3, "emoji": "flushed"}, {"at": 93.3, "emoji": "skull"}, {"at": 319.6, "emoji": "rofl"}])
CAM_SM = [0.025, 0.0, 0.235, 0.265]      # small facecam, top-left (browser layout), cropped tighter so he fills more height
C["c12_rent"] = dict(src="rent.mp4", words="rent.words.json", out="out/c12_rent_for_the_year.mp4",
    stack_at=[[0, 71.5, [CAM_SM, [0.34, 0.45, 0.66, 0.74]]], [71.5, 200, None]], movie_x=[[0, 200, 0.45, 1.6]],
    segments=[[19.46, 25.48, "exact"], [40.16, 48.09, "exact"], [64.67, 80.22, "exact"], [82.6, 85.4, "exact"]],
    hook_lines=[["LACY WILL PAY", "white"], ["A FAN'S RENT...", "red"]], hook_emoji="skull",
    keywords=["RENT", "YEAR", "LUCKY", "CONGRATULATIONS", "REST", "MONTH", "MONEY", "TECHNICALLY"],
    punch=[{"at": 79.5, "fx": True}], sfx=OPEN + zoom(41.7) + hit(79.5),
    emoji_pops=[{"at": 42.0, "emoji": "party"}, {"at": 79.8, "emoji": "skull"}])
C["c13_david"] = dict(src="david.mp4", words="david.words.json", out="out/c13_curse_on_david.mp4",
    stack_at=[[0, 41.6, [CAM_SM, [0.31, 0.32, 0.64, 0.44]]], [41.6, 200, [CAM_SM, [0.31, 0.15, 0.64, 0.27]]]],
    segments=[[18.79, 23.71, "exact"], [31.61, 37.7, "exact"], [39.34, 53.76, "exact"], [66.8, 75.3, "exact"], [80.38, 82.21, "exact"]],
    hook_lines=[["HATER ROASTED LACY", "white"], ["SO HE CURSED HIM", "red"]], hook_emoji="skull",
    keywords=["FACE", "HAIRCUT", "TERRIBLE", "DAVID", "STUB", "TOE", "BLOOD", "TOENAIL", "WISH", "SLEEP"],
    punch=[{"at": 67.6, "fx": True}, {"at": 72.3, "fx": True}], sfx=OPEN + zoom(39.6) + hit(67.6),
    emoji_pops=[{"at": 36.3, "emoji": "skull"}, {"at": 72.4, "emoji": "rofl"}])
C["c14_flash"] = dict(src="flash.mp4", words="flash.words.json", out="out/c14_admit_something.mp4",
    stack=[CAM_ML, [0.29, 0.15, 0.85, 0.74]],
    segments=[[26.77, 30.28, "exact"], [31.36, 39.2, "exact"], [40.6, 47.59, "exact"], [53.51, 58.94, "exact"]],
    hook_lines=[["LACY HAD TO ADMIT", "white"], ["SOMETHING TO CLIX", "red"]], hook_emoji="skull",
    keywords=["ADMIT", "CAMERA", "TITS", "CHAT", "STREAM", "RUINED", "PIG"],
    punch=[{"at": 35.8, "fx": True}, {"at": 43.0, "fx": True}], sfx=OPEN + hit(35.8) + zoom(43.0),
    emoji_pops=[{"at": 36.5, "emoji": "skull"}, {"at": 43.4, "emoji": "rofl"}, {"at": 57.6, "emoji": "angry"}])
C["c15_clixroast"] = dict(src="clixroast.mp4", words="clixroast.words.json", out="out/c15_clix_left_after_20_min.mp4",
    stack=[CAM_ML, [0.29, 0.15, 0.85, 0.74]],
    segments=[[29.2, 35.15, "exact"], [41.3, 49.8, "exact"], [65.83, 70.39, "exact"], [140.6, 148.94, "exact"], [364.27, 368.35, "exact"], [397.07, 402.6, "exact"]],
    hook_lines=[["CLIX LEFT LACY", "white"], ["AFTER 20 MINUTES", "red"]], hook_emoji="skull",
    keywords=["PAYING", "CLIX", "20", "MINUTES", "LOSER", "YEAT", "FNCS", "NEVER", "WIN", "JOSH", "ALLEN", "FINALS", "WON"],
    punch=[{"at": 42.9, "fx": True}, {"at": 367.4, "fx": True}], sfx=OPEN + zoom(42.9) + hit(147.9) + zoom(367.4),
    emoji_pops=[{"at": 47.3, "emoji": "skull"}, {"at": 148.0, "emoji": "rofl"}, {"at": 401.5, "emoji": "joy"}])
C["c16_fb"] = dict(src="fb.mp4", words="fb.words.json", out="out/c16_fake_facebook_at_14.mp4",
    stack=[CAM_SM, [0.25, 0.30, 0.75, 0.80]],
    segments=[[24.42, 27.28, "exact"], [36.91, 53.34, "exact"], [169.6, 184.79, "exact"]],
    hook_lines=[["LACY OPENED HIS", "white"], ["OLD FACEBOOK...", "red"]], hook_emoji="skull",
    keywords=["FACEBOOK", "LIE", "LARPING", "WALDAMEER", "COLLEGE", "14", "HIGH", "SCHOOL", "DOLLS", "CHILDHOOD", "LOSER"],
    punch=[{"at": 52.6, "fx": True}, {"at": 170.6, "fx": True}], sfx=OPEN + zoom(37.4) + hit(52.6) + zoom(170.6),
    emoji_pops=[{"at": 44.6, "emoji": "joy"}, {"at": 53.1, "emoji": "skull"}, {"at": 171.6, "emoji": "rofl"}])
C["c17_kbd"] = dict(src="kbd.mp4", words="kbd.words.json", out="out/c17_keyboard_kid.mp4",
    stack_at=[[0, 21, [CAM_TL, [0.25, 0.40, 0.80, 0.95]]], [21, 100, [CAM_TL, [0.31, 0.10, 0.99, 0.92]]],
              [200, 236.6, [CAM_TL, [0.43, 0.08, 1.0, 0.68]]], [236.6, 300, [CAM_TL, [0.47, 0.21, 0.72, 0.51]]]],
    segments=[[14.61, 20.51, "exact"], [22.91, 26.98, "exact"], [31.75, 35.13, "exact"], [230.71, 250.46, "exact"]],
    hook_lines=[["LACY PROMISED HIM", "white"], ["A KEYBOARD...", "red"]], hook_emoji="eyes",
    keywords=["COOL", "BOTH", "LAGGED", "CAUGHT", "DIP", "APEX", "PRO", "MINI", "BETTER", "KEYBOARD", "EXPLAIN", "BROKEN"],
    punch=[{"at": 33.0, "fx": True}, {"at": 234.3, "fx": True}], sfx=OPEN + hit(33.0) + zoom(234.3) + zoom(240.9),
    emoji_pops=[{"at": 34.0, "emoji": "eyes"}, {"at": 238.0, "emoji": "skull"}, {"at": 249.0, "emoji": "rofl"}])

# user (2026-12-09): every clip must have its OWN colour scheme + font - no shared look across a batch
W, K = [255, 255, 255], [0, 0, 0]
def L(hf, h1, h2, cf, mode, pal, kw, radius=0.15, stroke=K):
    return {"base": "classic", "hook_font": hf, "hook": [h1, h2], "cap_font": cf, "mode": mode, "palette": pal,
            "kw": kw, "radius": radius, "tilt": 0, "stroke": stroke}
LOOKS17 = {
 "c1_cheeser":   L("Anton-Regular.ttf", [W, K], [[34, 197, 94], W], "Montserrat-Black.ttf", "box", [[34, 197, 94]], [255, 230, 0]),          # green
 "c2_printer":   L("Bangers-Regular.ttf", [[255, 214, 0], K], [K, [255, 214, 0]], "Poppins-Black.ttf", "box", [[255, 196, 0]], [255, 255, 255], 0.3),  # yellow/black
 "c3_nub":       L("LilitaOne-Regular.ttf", [W, [236, 72, 153]], [[236, 72, 153], W], "LilitaOne-Regular.ttf", "box", [[236, 72, 153]], [255, 190, 230], 0.35),  # pink
 "c4_clix":      L("BebasNeue-Regular.ttf", [[14, 165, 233], W], [W, [14, 165, 233]], "ArchivoBlack-Regular.ttf", "color", [[56, 189, 248]], [255, 214, 70], 0.1),  # sky blue
 "c5_drew":      L("Montserrat-Black.ttf", [[147, 51, 234], W], [W, [147, 51, 234]], "Montserrat-ExtraBold.ttf", "box", [[147, 51, 234]], [250, 204, 21], 0.25),  # purple
 "c6_quiz":      L("Oswald[wght].ttf", [[249, 115, 22], W], [W, [249, 115, 22]], "Oswald[wght].ttf", "box", [[249, 115, 22]], [255, 237, 160], 0.12),  # orange
 "c7_backpack":  L("Poppins-Black.ttf", [[16, 185, 129], W], [K, [110, 231, 183]], "Poppins-ExtraBold.ttf", "color", [[52, 211, 153]], [255, 255, 255], 0.2),  # mint money green
 "c8_fat":       L("ArchivoBlack-Regular.ttf", [W, [220, 38, 38]], [[220, 38, 38], W], "Anton-Regular.ttf", "box", [[220, 38, 38]], [255, 214, 70], 0.08),  # red
 "c9_spoiled":   L("RubikMonoOne-Regular.ttf", [[250, 204, 21], K], [[59, 130, 246], W], "Lexend[wght].ttf", "box", [[59, 130, 246]], [250, 204, 21], 0.15),  # blue+yellow
 "c10_raid":     L("Bangers-Regular.ttf", [[168, 85, 247], W], [[34, 211, 238], K], "Bangers-Regular.ttf", "color", [[34, 211, 238]], [216, 180, 254], 0.3),  # neon purple/cyan
 "c11_chris":    L("Anton-Regular.ttf", [K, W], [[244, 63, 94], W], "Poppins-Black.ttf", "box", [[244, 63, 94]], [253, 186, 116], 0.2),  # black + rose
 "c12_rent":     L("LilitaOne-Regular.ttf", [[22, 163, 74], W], [W, [22, 163, 74]], "Montserrat-Black.ttf", "box", [[22, 163, 74]], [187, 247, 208], 0.3),  # cash green
 "c13_david":    L("ArchivoBlack-Regular.ttf", [K, [250, 204, 21]], [[250, 204, 21], K], "ArchivoBlack-Regular.ttf", "color", [[250, 204, 21]], [255, 120, 60], 0.05),  # black + yellow
 "c14_flash":    L("Montserrat-Black.ttf", [[219, 39, 119], W], [W, [219, 39, 119]], "Lexend[wght].ttf", "color", [[244, 114, 182]], [255, 255, 255], 0.4),  # hot pink
 "c15_clixroast": L("BebasNeue-Regular.ttf", [[37, 99, 235], W], [[234, 88, 12], W], "Oswald[wght].ttf", "box", [[37, 99, 235]], [251, 146, 60], 0.1),  # blue + orange
 "c16_fb":       L("Poppins-Black.ttf", [[24, 119, 242], W], [W, [24, 119, 242]], "Poppins-Black.ttf", "box", [[24, 119, 242]], [147, 197, 253], 0.2),  # facebook blue
 "c17_kbd":      L("RubikMonoOne-Regular.ttf", [[124, 58, 237], W], [[6, 182, 212], K], "Montserrat-ExtraBold.ttf", "box", [[124, 58, 237]], [103, 232, 249], 0.15),  # RGB violet/cyan
}
for n, d in C.items():
    if len(sys.argv) > 1 and n not in sys.argv[1:]:
        continue
    s = dict(base, name=n, **d)
    s["look"] = LOOKS17[n]
    json.dump(s, open(f"v2/{n}.json", "w"), indent=1)
    print(n, round(sum(b - a for a, b, *_ in s["segments"]), 1), "s")
