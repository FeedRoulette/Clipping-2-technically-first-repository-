"""Howard Lutnick campaign (Dec 22), GaryVee x Howard Lutnick PART 2 (44 min, 1280x720 29.97).
Brief: 30-90 s, ONLY the brief's approved moments, Howard the main speaker, one story per clip, hook text in the first
second, captions the whole clip, name line "Howard Lutnick | US Commerce Secretary", calm music, no drama edits, no
outside footage (stock B-roll banned) and never splice words into a new sentence (only fillers/pauses/host lines cut).
Pieces = (first word start, last word start[, {emax, smin, s, e}]) in EPISODE seconds (c10/w2/NAME.aligned.json).
broll = (first piece idx, last piece idx, cover file in c10/stock, offset s): Gary-only camera shots under Howard's words
are covered with Howard LISTENING (mouth closed) from the same video (cov1 = 1848.3 s, cov2 = 1860.1 s)."""
C10 = "/tmp/claude-0/s/875476344105/scratchpad/c10"
G = {  # Gary-only camera shots (shot sheets c10/ss) inside the chosen ranges
    "never": [(530.63, 535.87), (559.53, 570.10)],
    "fid": [(1330.33, 1333.37), (1361.06, 1365.36)],
    "money": [(905.04, 909.71)],
    "pct": [], "msft": [],
}
C = {
    "never": dict(w="neverx", hook=["His best team could have quit after 9/11.", "Instead, they showed up at his home"],
        pieces=[(507.87, 508.47), (510.11, 511.45),                      # They all stand up and they surround me and they say we're never leaving.
                (438.87, 441.41, {"e": 442.10}), (442.33, 444.51, {"e": 445.00}), (446.08, 447.56, {"s": 445.98}),  # So my LA office, it's my best office. These guys are outrageously successful producers in equity...
                                                                         # (his "okay?" fillers at 442.16 + 445.36 cut; the aligner had no words for them, large-v3 timings)
                (467.70, 471.00),                                        # They could go across the street. They could work for anybody and make tons of dough.
                (471.80, 474.46), (475.44, 477.68, {"e": 477.99}), (478.72, 481.02), (481.50, 484.98),   # "you know" 477.98-478.68 cut  # And I know what they're gonna do ... I'm screwed.
                (485.66, 485.66), (486.88, 487.32),                      # So we have this memorial.
                (488.29, 489.08), (490.99, 492.13),                      # It's a monstrous thing, incredibly emotional and brutal.
                (492.89, 493.57), (495.55, 496.03), (497.27, 498.41), (499.23, 500.01),  # So I go back to my apartment, they're all there, the whole office, 12 guys, and they're all in my living room.
                (501.37, 505.41),                                        # So I walk in the living room and my heart is exploded out of my chest because I know this is it.
                (507.79, 508.47), (510.11, 511.45),                      # And they all stand up, and they surround me and they say we're never leaving.
                (528.89, 529.21),                                        # These are superheroes.
                (530.73, 531.73), (532.93, 535.50),                      # This is someone who went from making five million dollars a year to making a hundred thousand  (Gary shot -> cover)
                (535.96, 536.84), (537.72, 538.82), (540.68, 541.06),    # so he could help other people and build their families back up and they never left.
                (541.94, 544.60),                                        # They stayed with me and they never left and they helped us rebuild the company.
                (546.64, 549.06), (550.98, 552.60),                      # The only way a guy like me can rebuild, you gotta realize it's on the shoulders of other people.
                (553.20, 559.34, {"emax": 559.50})],                     # If anybody says, oh Howard, you did it, it's like, no, no. What we did is you reap the seeds that you sow.
        kw=["never", "leaving", "best", "anybody", "screwed", "12", "heart", "superheroes", "million", "thousand", "families", "rebuild", "shoulders", "sow"],
        broll=[(22, 23, "cov1.mp4", 0.3)]),
    "pct": dict(hook=["His employees gave part of their pay", "to 9/11 families they never met.", "So he gave them part of his company"],
        pieces=[(1707.64, 1709.86), (1710.86, 1712.12), (1712.76, 1715.96),  # How do I go forward in my life and try to become a successful guy when I have all my employees, they all gave 25% of their pay.
                (1718.82, 1720.58),                                      # So I employed someone for 200 grand.
                (1721.50, 1727.51),                                      # They gave 50 grand ... because they keep getting raises.
                (1728.96, 1732.71), (1733.41, 1734.21),                  # So that person's giving $350,000 to my families. And they didn't even know them.
                (1738.93, 1741.27),                                      # So I got all these employees, they're just fantastic human beings.
                (1742.11, 1744.37), (1745.53, 1748.35), (1748.85, 1749.31),  # How do I go on with my life, become some rich guy when I have all these people give that? So I can't do it. So here's what I do.
                (1750.55, 1754.17, {"e": 1754.44}), (1755.11, 1762.11),   # Gary's "yep" 1754.44-1754.72 cut                  # It's 2008 ... the financial crisis. But my company's strong enough ... But it's a weird IPO.
                (1763.45, 1763.61), (1765.29, 1767.61),                  # I give those employees 15% of the company from mine.
                (1768.55, 1769.19), (1770.27, 1770.59),                  # I just give it to them in the IPO.
                (1778.65, 1779.64), (1781.42, 1782.48),                  # And then of course I double it, because they saved my life.
                (1784.76, 1785.60), (1786.14, 1786.14, {"s": 1786.085}), (1786.92, 1788.56),  # My insides were shredded and it was them who sewed it back together again. ("sh" onset 1786.09 by RMS: aligner start clipped it -> "dreaded")
                (1791.00, 1792.36),                                      # My employees, they own 30% of the company.
                (1793.84, 1794.24), (1795.86, 1796.40), (1797.50, 1798.46), (1799.58, 1799.58)],  # What do they own now? 30% of the company. What was my turnover like? Zero.
        kw=["25%", "200", "350,000", "know", "fantastic", "rich", "2008,", "IPO.", "15%", "double", "saved", "life.", "30%", "Zero."],
        fixes=[[1719.36, "employed"], [1766.27, "15%"]]),
    "fid": dict(hook=["The day his firm reopened after 9/11,", "Fidelity made a call", "nobody on Wall Street expected"],
        pieces=[(1304.90, 1306.46),                                      # Fidelity, the giant money manager, we all know.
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
        broll=[(12, 12, "cov2.mp4", 0.3)], speed=1.05,   # "I" onset of "I announced" at 1354.25 by RMS
        fixes=[[1354.76, "was hungry"]]),
    "money": dict(hook=["After 9/11 his firm was bleeding money.", "He sent the families", "$92 million anyway"],
        pieces=[(855.52, 856.12), (857.54, 857.84),                      # We were giving 25% of our payroll.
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
        broll=[(13, 13, "cov2.mp4", 0.3)], speed=1.05),
    "msft": dict(hook=["After 9/11 his firm's systems were gone.", "Then Microsoft and Cisco", "showed up for free"],
        pieces=[(1158.66, 1160.26),                                      # Right after 9/11, we have passwords.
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
}
