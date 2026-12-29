"""Howard Lutnick campaign (Dec 22), GaryVee x Howard Lutnick PART 2 (44 min, 1280x720 29.97).
Brief: 30-90 s, ONLY the brief's approved moments, Howard the main speaker, one story per clip, hook text in the first
second, captions the whole clip, name line "Howard Lutnick | US Commerce Secretary", calm music, no drama edits, no
outside footage (stock B-roll banned) and never splice words into a new sentence (only fillers/pauses/host lines cut).
Pieces = (first word start, last word start[, {emax, smin, s, e}]) in EPISODE seconds (c10/w2/NAME.aligned.json).
broll = (first piece idx, last piece idx, cover file in c10/stock, offset s): Gary-only camera shots under Howard's words
are covered with Howard LISTENING (mouth closed) from the same video (cov1 = 1848.3 s, cov2 = 1860.1 s)."""
C10 = "/tmp/claude-0/s/875476344105/scratchpad/c10"
G_SRC = {  # Gary-only camera shots in the ORIGINAL file (patched in ep_patched.mp4 with cutaway_patch.py) (shot sheets c10/ss) inside the chosen ranges
    "never": [(530.63, 535.87), (559.53, 570.10)],
    "fid": [(1330.33, 1333.37), (1361.06, 1365.36)],
    "money": [(905.04, 909.71)],
    "pct": [], "msft": [],
}
G = {  # Dec 29: Gary-only / All-In-host-only shots inside the new ranges (checker only; never used under Howard's words)
    "pivot": [(1865.43, 1871.17), (1875.11, 1876.84), (1898.73, 1907.31), (1936.94, 1945.11)],
    "family": [(5905.08, 5907.04), (5909.08, 5911.21), (5915.08, 5917.00)],
}
C = {
    "never": dict(w="neverx", hook=["HIS BEST TEAM COULD HAVE QUIT", "HERE'S WHAT THEY DID INSTEAD"],
        pieces=[(502.29, 505.41, {"s": 502.29}),                                      # COLD OPEN (Dec 23, user: "start in that high intensity moment"): My heart is exploded out of my chest because I know this is it.
                (438.87, 441.41, {"e": 442.10}),                         # So my LA office, it's my best office.
                (467.70, 471.00),                                        # They could go across the street. They could work for anybody and make tons of dough.
                (471.80, 474.46), (475.44, 475.76), (477.68, 477.68, {"e": 477.99}), (478.72, 479.04),  # And I know what they're gonna do. They're gonna tell me, I'm sorry, Howard. We love you. But we got to go.
                (492.89, 493.57), (495.55, 496.03), (497.27, 498.41),    # So I go back to my apartment, they're all there, the whole office, 12 guys.
                (501.37, 502.03),                                        # So I walk in the living room  (heart line is the cold open)
                (507.79, 508.47), (510.11, 511.45),                      # And they all stand up, and they surround me and they say we're never leaving.
                (528.89, 529.21),                                        # These are superheroes.
                (530.73, 531.73), (532.93, 535.50), (535.96, 536.84),    # This is someone who went from making five million dollars a year to making a hundred thousand so he could help other people  (Gary shot patched in source)
                (541.94, 544.60),                                        # They stayed with me and they never left and they helped us rebuild the company.
                (546.64, 549.06), (550.98, 552.60, {"emax": 553.10})],   # The only way a guy like me can rebuild, you gotta realize it's on the shoulders of other people.
        kw=["never", "leaving.", "best", "anybody", "sorry,", "12", "heart", "superheroes.", "million", "thousand", "rebuild", "shoulders"]),
    "pct": dict(hook=["HIS STAFF PAID 9/11 FAMILIES", "SO HE GAVE THEM HIS COMPANY"],
        pieces=[(1784.76, 1785.60), (1786.14, 1786.14, {"s": 1786.05}), (1786.92, 1788.56),  # COLD OPEN: My insides were shredded and it was them who sewed it back together again.
                (1707.64, 1709.86), (1710.86, 1712.12), (1712.76, 1715.96),  # How do I go forward in my life and try to become a successful guy when I have all my employees, they all gave 25% of their pay.
                (1718.82, 1720.58),                                      # So I employed someone for 200 grand.
                (1721.50, 1727.51),                                      # They gave 50 grand ... because they keep getting raises.
                (1728.96, 1732.71), (1733.41, 1734.21),                  # So that person's giving $350,000 to my families. And they didn't even know them.
                (1748.85, 1749.31),                                      # So here's what I do.
                (1759.91, 1760.91), (1761.23, 1762.11),                  # We take the company public. But it's a weird IPO.
                (1763.45, 1763.61), (1765.29, 1767.61),                  # I give those employees 15% of the company from mine.
                (1768.55, 1769.19), (1770.27, 1770.59),                  # I just give it to them in the IPO.
                (1778.65, 1779.64), (1781.42, 1782.48),                  # And then of course I double it, because they saved my life.
                (1793.84, 1794.24), (1795.86, 1796.40), (1797.50, 1798.46), (1799.58, 1799.58)],  # What do they own now? 30% of the company. What was my turnover like? Zero.
        kw=["25%", "200", "350,000", "know", "IPO.", "15%", "double", "saved", "life.", "30%", "Zero."],
        fixes=[[1719.36, "employed"], [1766.27, "15%"]]),
    "fid": dict(hook=["THE DAY HIS FIRM REOPENED", "FIDELITY MADE THIS CALL"],
        pieces=[(1352.14, 1352.74),                                      # COLD OPEN: We were killed with kindness.
                (1304.90, 1306.46),                                      # Fidelity, the giant money manager, we all know.
                (1307.32, 1307.44), (1308.28, 1309.12),                  # The guy who runs it calls me
                (1309.56, 1310.74), (1312.02, 1312.38), (1313.46, 1315.01),  # and he says, listen, our board has met and we've decided we're going to do all our business with you today.
                (1315.68, 1316.48), (1319.37, 1319.91),                  # And I'm like, no, no, no, don't do it.
                (1319.95, 1320.99),                                      # He goes, sorry, the board met.
                (1322.77, 1324.03), (1324.33, 1325.45),                  # We know it won't work out well. We know it, but we're cool with it.
                (1327.49, 1329.35),                                      # We send their runner over with all our orders.
                (1330.65, 1331.47),                                      # Good luck, and he hangs up.  (Gary shot -> cover)
                (1334.75, 1335.99),                                      # So we get all this business.
                (1337.97, 1339.55), (1340.65, 1340.97),                  # We just hired a few, we have no idea. It's mayhem
                (1342.35, 1345.65),                                      # and we do whatever business we can do ... it's unbelievable.
                (1346.17, 1347.45), (1347.63, 1350.92, {"e": 1351.14}),  # All these people are trying to help us, but I go home that night and my wife says, what happened today? I go,
                (1352.14, 1352.74),                                      # we were killed with kindness.  ("uh" cut; aligner squeezed "I go" into 0.04 s -> e by RMS)
                (1354.34, 1356.86, {"s": 1354.22}),                                      # I announced I was hungry and everyone in the world stuck a piece of bread in my mouth.
                (1357.68, 1359.42)],                                     # And that doesn't really work out for the guy with the bread in his mouth.
        kw=["Fidelity,", "board", "all", "today.", "don't", "cool", "orders.", "luck,", "mayhem", "unbelievable.", "help", "kindness.", "hungry", "bread"],
        speed=1.05,   # "I" onset of "I announced" at 1354.25 by RMS
        fixes=[[1354.76, "was hungry"]]),
    "money": dict(hook=["HIS FIRM WAS BLEEDING MONEY", "HE STILL SENT FAMILIES $92M"],
        pieces=[(896.08, 898.82, {"s": 895.98}),                                      # COLD OPEN: I send $92 million out to the families in October.
                (855.52, 856.12), (857.54, 857.84),                      # We were giving 25% of our payroll.
                (859.80, 861.85),                                        # But I'm not gonna announce that, that's not the way it works.
                (863.28, 865.69), (865.85, 865.85), (867.19, 869.79),    # If we offered you a job for $200,000, I said, listen, I can only give you 150, but we're gonna send 50 to the family.
                (870.09, 872.11),                                        # So every two weeks we start sending money to the families.
                (876.01, 880.33),                                        # But I'm just worried about stopping the bleeding first, because I've got to figure out how to make the company survive
                (882.19, 885.41),                                        # we're just losing money and the families need money and I don't know what to do.
                (885.61, 888.17),                                        # So I take my $100 million, I send it out to the families.
                (892.73, 898.82),                                        # I put $5 million in the relief fund, I cover the bleeding for $3 million and I send $92 million out to the families in October.
                (899.36, 901.38),                                        # And then the media just stops.
                (903.62, 904.66, {"emax": 905.0}),                       # because what do you do
                (905.18, 906.60)],                                       # when someone does what they say they're going to do?  (Gary shot -> cover)
        kw=["25%", "payroll.", "announce", "150,", "50", "two", "weeks,", "survive", "$100", "$92", "October.", "stops.", "say", "do?"],
        speed=1.05),
    "msft": dict(hook=["9/11 WIPED OUT HIS SYSTEMS", "MICROSOFT AND CISCO SHOWED UP"],
        pieces=[(1203.23, 1207.14),                                      # COLD OPEN: They sent 20 18-wheelers with every piece of equipment known to mankind
                (1158.66, 1160.26),                                      # Right after 9/11, we have passwords.
                (1165.92, 1166.20, {"e": 1166.76}), (1167.68, 1167.68, {"s": 1167.66, "e": 1168.36}), (1168.58, 1168.74),  # We have a password depository at the firm ("uh" 1166.62-1167.22 cut, large-v3 + RMS)
                (1171.27, 1174.91),                                      # and then we had offsite under Two World Trade Center, by the way, 15 minute walk.
                (1175.95, 1180.93),                                      # So everybody's dead, the repository's dead and the offsite repository is destroyed.
                (1181.63, 1182.07), (1183.27, 1184.75),                  # So you know what we did? Microsoft sent me 50 people
                (1185.61, 1186.53), (1186.97, 1189.43),                  # and we went to our backup site and 50 people flew in and they broke into our systems.
                (1190.15, 1191.11),                                      # They worked all day, every day.
                (1192.19, 1195.27),                                      # They sent them for free. They just put them on a plane and sent them there.
                (1200.43, 1201.04),                                      # You know the firm Cisco?
                (1203.23, 1208.86),                                      # They sent 20 18-wheelers with every piece of equipment known to mankind as far as the eye could see.
                (1209.04, 1212.80),                                      # So if we needed something like modems or this and that, they'd just take it off the truck and bring it in.
                (1213.18, 1214.62)],                                     # These people were amazing.
        kw=["passwords,", "destroyed.", "Microsoft", "50", "free.", "plane", "Cisco?", "18-WHEELERS", "mankind", "amazing"],
        fixes=[[1159.08, "9/11,"], [1159.24, ""], [1204.78, "18-WHEELERS"], [1205.32, ""]]),
    # ---- Dec 29: round 3. Part 2 approved moments not yet clipped + the All-In approved moments (1:37:33-1:39:12)
    "dinner": dict(hook=["HE TOOK HIS TOP 6 PEOPLE TO DINNER", "AND DOUBLED THEIR STAKE"],   # brief: Part 2 1:11-2:10, stop at 2:10
        pieces=[(94.93, 96.83, {"s": 94.85}),                                        # COLD OPEN: I tell them I love them. I double their stake in the company from mine.
                (67.66, 68.80, {"e": 69.55}), (71.04, 72.94, {"e": 73.30}), (74.20, 75.04, {"s": 74.14}),  # "okay" + "I'm, I'm" cut                          # It's April 2001. I decide I'm going to declare victory in life. I'm not 40 yet.
                (77.96, 83.42),                                          # I take each of my top six executives out to dinner alone. One-on-one.
                (83.95, 88.83),                                          # I get up from the table. I walk around the table and I kiss them. I tell them I love them.
                (91.67, 93.25),                                          # We grew up together. We built a company together.
                (97.31, 101.41),                                         # I just give them, I don't know, 25, 50 million each. And I just give it to them.
                (102.15, 104.63),                                        # And I say, look, I love you. I declare victory.
                (105.95, 112.91),                                        # I got little kids. Every day my little kids are out of school, I'm out. I'm out. I'm going to go live my life with my kids.
                (128.72, 129.40), (129.98, 130.58)],                     # You guys can run it. And I declare victory.
        kw=["love", "double", "stake", "April", "2001.", "victory", "40", "six", "executives", "dinner", "kiss", "together.", "million", "kids.", "run"]),
    "pivot": dict(hook=["THE MOST IMPORTANT WORD", "HE EVER LEARNED"],              # brief: Part 2 31:14-33:13 (pivot + climbing the mountain)
        pieces=[(1993.64, 1996.82),                                      # COLD OPEN: I think the most important word that I learned was pivot.
                (1881.62, 1884.40), (1885.82, 1889.06),                  # You're in your lane. You got it. You know what you're doing. But that is not going to stay with you for your life.
                (1892.44, 1895.28, {"e": 1896.15}),  # stop before "You're just, you're declining"                                     # The pivot must happen or you're just degrading. You're declining.
                (1953.21, 1955.47), (1960.11, 1961.41, {"emax": 1962.70}),  # I realized that when you're climbing the mountain, you don't look around at the view.
                (1966.82, 1970.10),                                      # And then what happens is you get to the top of the hill and all of a sudden there's a view.
                (1972.88, 1980.86),                                      # And so you got to realize that while you're in your lane, you're just staring at the rocks. If you can get your head up and look around, every once in a while you'll see a new view
                (1981.64, 1990.54), (1991.32, 1992.78)],                 # because if you're really good at your lane, the next path will present to you, but you have to be awake enough to see it. If you're just staring at (the) the rocks, you'll never see it.
        kw=["important", "word", "pivot.", "lane.", "life.", "pivot", "declining.", "mountain,", "view.", "top", "rocks.", "head", "new", "view", "path", "awake", "never"]),
    "pick": dict(hook=["HIS ADVICE TO EVERY", "YOUNG PERSON"], speed=1.0,         # brief: Part 2 42:41-43:27
        pieces=[(2576.23, 2581.77),                                      # COLD OPEN: Learn to be great. Find greatness, meet greatness, learn to be great. Everything in your life should be great.
                (2567.07, 2568.36),                                      # Be great. At something.
                (2568.76, 2575.55),                                      # Learn to be great at something. I don't care what it is because that greatness will then help you on the next thing you do.
                (2582.65, 2588.39),                                      # Let's say you take four courses and you suck at three. Don't suck at four. If you suck at four, you suck.
                (2589.83, 2596.39),                                      # But pick one and say, all right, I'm gonna get straight A in this, because you know what, I see it, I like it,
                (2596.69, 2602.76)],                                     # to prove to your parents, to your friends, to yourself, that part that you can be great.
        kw=["great.", "greatness,", "great", "something.", "care", "four", "courses", "suck", "pick", "one", "straight", "prove", "parents,", "friends,", "yourself"]),
    "family": dict(w="allin_family", hook=["MARRIED 30 YEARS", "\"I HAVE THE BEST WIFE\""], speed=1.05,   # brief: All-In 1:37:33-1:38:16 (example 4) + 1:38:08-1:39:12 (his four kids)
        extra={"src": C10.replace("c10", "d11") + "/ep.mp4"},
        pieces=[(5853.84, 5854.76, {"s": 5854.11}), (5855.44, 5856.22), (5857.34, 5858.08),   # COLD OPEN: I have the best wife. I've been married 30 years. She lets me be me.
                (5858.74, 5860.02), (5861.10, 5861.74),                  # And she's gorgeous, spectacular. I love my girl.
                (5863.62, 5864.92),                                      # She agreed. I mean, imagine this.
                (5866.42, 5872.51),                                      # I'm not joining the government. I'm not joining the government. I'm doing this DOGE thing with Elon. I'm not joining. I'm not joining. Honey, we got to move.
                (5875.06, 5876.71), (5878.83, 5879.93),                  # Two weeks after election day, I'm like, we're moving. In five weeks we're gonna live in Washington.
                (5882.47, 5885.61), (5886.53, 5888.15),                  # So the fact that that wasn't unsettling would be the understatement of a lifetime. But she's been the most supportive and fantastic.
                (5888.67, 5889.09),                                      # I have four kids.
                (5891.29, 5893.47), (5894.49, 5895.37),                  # My oldest son, about to turn 29, I was taking him to kindergarten, so that's why I'm alive.
                (5902.21, 5904.27),                                      # The two oldest boys are running Cantor now.
                (5939.92, 5941.18),                                      # My daughter is going to go to med school,
                (5944.24, 5944.94), (5946.60, 5947.20), (5948.04, 5948.60, {"e": 5948.95}),  # my youngest son, he's going to (uh) start Duke in the fall.
                (5950.42, 5950.92)],                                     # So I have the best kids.
        kw=["best", "wife.", "30", "years.", "gorgeous,", "spectacular.", "love", "girl.", "move.", "Washington", "supportive", "fantastic", "four", "kids.", "kindergarten", "alive", "Cantor", "med", "Duke", "kids."],
        fixes=[[5903.93, "Cantor"], [5879.93, "Washington."]]),
}
