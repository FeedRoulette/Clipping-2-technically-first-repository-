"""Guillaume Dulude on Pantelis (Dec 21, 65 min). Pieces = (first word start, last word start[, {emax/smin}]) in episode s.
broll = (first piece idx, last piece idx, stock file in d9/stock, offset s) -> full-screen insert exactly on piece edges.
H = host-only camera shots (cuts.txt + frame sheets); mk9 flags any that show under Guillaume's words."""
D9 = "/tmp/claude-0/s/875476344105/scratchpad/d9"
H = {
    "namibia": [(175, 177.67), (190.17, 191.67), (237.67, 239.67)],
    "lovewife": [(997.17, 998.67), (1012.67, 1016.17), (1017.67, 1019.17), (1043.12, 1046)],
    "firstdate": [(2790, 2793.17), (2803.17, 2804.67), (2816.67, 2818.17), (2819.67, 2829.17), (2841.17, 2842.67), (2854.67, 2856)],
    "blind": [(1143.67, 1145.17), (1167.67, 1169.17)],
    "nuclear": [(1285.17, 1286.67), (1309.17, 1310.67), (1354.67, 1356.17)],
    "five": [(1402.67, 1404.17), (1424.17, 1425.67), (1432.67, 1435.17), (1469.17, 1470.67), (1475.67, 1477.17)],
    "sell": [(1067.625, 1069.125), (1097.125, 1098.625)],
    "overshare": [(2970.667, 2972.167), (2975.667, 2977.167), (2985.167, 2986.167), (2987.667, 2992.167), (2997.167, 2998.667),
                  (3022.667, 3027.667), (3061.667, 3063.167)],
    "enough": [(3440.17, 3441.67), (3449.67, 3451.17), (3463.17, 3464.67), (3466.17, 3467.67), (3473.17, 3474.67),
               (3484.17, 3485.67), (3518.17, 3520.67), (3529.17, 3530.67)],
    "court": [(490.17, 494.17), (522.17, 531.17), (544.17, 545.67), (546.67, 548.17), (573.17, 574.17), (575.67, 578.67), (605.67, 609.17),
              (610.67, 615.17), (616.67, 621.67), (648.67, 652.17), (673.17, 674.67), (684.67, 686.67), (704.67, 706.17), (731.17, 748.67),
              (760.67, 762.67), (770.17, 771.67), (790.67, 799.67), (821.17, 823.67), (826.17, 828.67)],
    "danger": [(238, 239.67), (251.17, 257.67), (271.17, 272.67), (286.67, 288.17), (294.17, 295.17), (296.67, 315.17), (332.17, 333.67),
               (362.17, 366.17), (368.17, 373.67)],
    "change": [(1768.67, 1778.17), (1781.67, 1783.67), (1790.17, 1792.67), (1814.67, 1816.17), (1834.17, 1836.67), (1840.67, 1842.17),
               (1847.67, 1849.17), (1867.17, 1868.67)],
    "bored": [(2895.67, 2897.17), (2905.17, 2906.67), (2934.17, 2935.67)],
    "couple": [(1915, 1930.17), (1946.17, 1947.67), (1969.17, 1970.67), (1982.67, 1984.17), (1995.17, 1996.67), (2024.17, 2026)],
    "exclude": [(1469.17, 1470.67), (1475.67, 1477.17), (1496.17, 1497.17), (1498.67, 1501.17), (1525.67, 1527.17), (1543.17, 1544.17),
                (1545.17, 1546.67), (1550.67, 1552.17), (1561.67, 1563.17), (1574.17, 1575.67)],
    "workshop": [(2724.17, 2725.17), (2726.67, 2729.17), (2751.17, 2752.67), (2781.67, 2783.17), (2789.17, 2793.17)],
    "hate": [(1647.17, 1648.67), (1654.67, 1656.67), (1689.67, 1691.17), (1695.67, 1697.17), (1707.17, 1708.67), (2240, 2244.17)],
    "self": [(2150.17, 2151.67), (2170.17, 2173.67), (2188.67, 2192), (3386.67, 3388.17), (3406.17, 3407.67)],
    "trust": [(3625, 3629.17), (3648.17, 3649.67), (3655.17, 3657.17), (3658.17, 3659.67), (3663.67, 3665.17), (3686.67, 3688)],
    "tribes": [(876, 877.67), (890.67, 892.17), (923.17, 927.67), (941.17, 942.67), (952.67, 955.17)],
    "goal": [(1867.17, 1868.67), (1884.17, 1885.67), (1915, 1930.17)],          # Dec 30 (1904.17-1914.67 and 1930.17-1938.17 are splits)
    "build": [(1607.17, 1608.67), (1633.67, 1635.17), (1647.17, 1648.67), (1654.67, 1656.67)],  # 1595.67-1607.17, 1624.67-1633.67 splits
    "psych": [(493, 494.17), (522.17, 531.17), (544.17, 545.67), (546.67, 548.17)],
}
G9 = None
C = {
    "namibia": dict(hook=["HE CRASHED 10 TIMES", "CROSSING THE DESERT"], accent=[255, 170, 40], music="595.mp3",
        pieces=[(217.59, 218.71, {"s": 217.47}),                    # I crashed like 10 times.
                (182.90, 184.86), (185.84, 188.00),  # The goal was to cross Namibia on paramotor. No one has ever done it before, it's really hard.
                (210.73, 211.21),                    # We didn't succeed.
                (215.05, 215.05), (215.83, 217.33, {"emax": 217.47}),  # My [uh] engine was failing all the time.
                (221.29, 223.68),                    # There's nothing over there, so nobody's gonna help you.
                (229.28, 232.58)],                   # It took us like three months and we were supposed to do it in three weeks.
        kw=["crashed", "10", "Namibia", "paramotor", "No", "succeed", "engine", "failing", "nothing", "nobody's", "help", "months", "weeks"],
        emoji=[(218.3, "exploding"), (230.0, "skull")],
        broll=[(6, 6, "4149.mp4", 1.0)]),
    "lovewife": dict(hook=["I ASKED TRIBESMEN", "\"DO YOU LOVE YOUR WIFE?\""], accent=[255, 90, 120], music="595.mp3",
        pieces=[(1001.76, 1003.74),                  # Do you love your wife? I ask a man.
                (1005.92, 1006.16), (1007.14, 1007.37), (1008.23, 1008.81),  # I need translator / and they discuss / for 15 minutes.
                (1009.21, 1010.65),                  # I'm like, that's such an easy question.
                (1012.75, 1014.49),                  # He's like, it's easy for you to know how annoying this bitch is.  (host shot -> b-roll)
                (1023.79, 1024.71), (1027.65, 1028.49),  # And I come back and say / do you really love?
                (1029.35, 1031.82),                  # And they're like, what the hell? What do you mean?
                (1035.18, 1036.52),                  # They're like, I don't know.
                (1038.74, 1040.62)],                 # Yeah, I love her. She's my wife.
        kw=["love", "wife?", "15", "minutes.", "easy", "annoying", "B*TCH", "really", "hell?", "know.", "wife."],
        fixes=[[1014.25, "B*TCH"]], emoji=[(1014.3, "joy"), (1036.0, "eyes")],
        broll=[(5, 5, "40601.mp4", 2.0)]),
    "firstdate": dict(hook=["WHY YOUR FIRST DATE", "NEVER GETS A SECOND"], accent=[90, 200, 255], music="587.mp3",
        pieces=[(2799.40, 2800.54),                  # Men talk the whole date.
                (2801.68, 2802.92, {"emax": 2803.16}),                  # They speak all the time.
                (2805.49, 2806.91),                  # The main feedback I have from
                (2808.59, 2809.39),                  # women that go on dates
                (2811.71, 2812.25),                  # it didn't really click.
                (2812.57, 2812.87), (2813.27, 2814.05),  # It was just / talking all the time.
                (2833.45, 2836.01),                  # They don't know when to listen. They don't know how to shine.
                (2843.60, 2847.84),                  # How do you create this intimacy where you want to see each other again on the second date?
                (2848.44, 2849.72)],                 # It's a very precise dance.
        kw=["whole", "date.", "speak", "feedback", "women", "click.", "talking", "listen.", "shine.", "intimacy", "second", "dance."],
        emoji=[(2812.2, "no")]),
    "blind": dict(hook=["LOVE IS BLIND", "THE RELATIONSHIP ISN'T"], accent=[200, 120, 255], music="587.mp3",
        pieces=[(1162.67, 1165.51),                  # Love is blind, but not the relationship.
                (1166.81, 1170.03),                  # The relationship starts after they see each other. (host shot -> b-roll)
                (1170.73, 1172.83),                  # When they don't see each other, they're in love.
                (1181.45, 1182.35), (1184.08, 1185.15),  # Love is a projection. / It's something you build yourself.
                (1188.66, 1189.14),                  # You need a story.
                (1199.56, 1202.96), (1204.22, 1204.82)],  # It's going to break my heart to say that, but you don't even need a human to feel in love.
        kw=["blind,", "relationship.", "see", "love.", "projection.", "yourself.", "story.", "heart", "human"],
        emoji=[(1200.4, "cry")],
        broll=[(1, 1, "4636.mp4", 1.0)]),
    "nuclear": dict(hook=["THE BIGGEST DIVORCES", "WERE THE CRAZIEST LOVERS"], accent=[255, 60, 60], music="595.mp3",
        pieces=[(1333.73, 1334.89, {"e": 1336.06}), (1336.97, 1340.27),  # The biggest divorces / are people that are crazy and obsessed with each other. (2 s pause cut)
                (1293.92, 1296.18),                  # If I'm in love with you, I have this whole potential of energy.
                (1313.59, 1315.19),                  # If you betray me,
                (1326.79, 1331.81),                  # it's nuclear energy, but it will flip on the other side of the coin, which will be hate.
                (1348.06, 1349.72),                  # You will have a nuclear war
                (1351.52, 1352.72)],                 # and it can flip back in love.
        kw=["biggest", "divorces", "crazy", "obsessed", "love", "energy.", "betray", "nuclear", "hate.", "war", "flip", "love."],
        emoji=[(1349.5, "exploding")]),
    "five": dict(hook=["IF YOU'RE A 5", "YOU WON'T DATE A 9"], accent=[120, 230, 120], music="587.mp3",
        pieces=[(1457.09, 1461.45),                  # If you're a five, you're not going to select a nine because the chances of rejection are too high.
                (1462.89, 1464.40),                  # Your brain will just not let you.
                (1465.20, 1465.50),                  # You're not saying
                (1467.08, 1468.26),                  # I am dating Rihanna
                (1469.96, 1470.60),                  # this year, it's going to happen. (host shot -> b-roll over both)
                (1440.79, 1442.59), (1444.31, 1447.71),  # Most of the time men and women / will select each other with the same kind of hierarchy number.
                (1451.23, 1452.01)],                 # It's called a match hypothesis.
        kw=["five,", "nine", "rejection", "brain", "Rihanna", "year,", "same", "hierarchy", "match", "hypothesis."],
        emoji=[(1468.3, "joy")],
        broll=[(3, 4, "51657.mp4", 3.0)]),
    "enough": dict(w="coffee", hook=["HIS WIFE SAID", "\"THAT'S ENOUGH\""], accent=[255, 200, 60], music="595.mp3",
        pieces=[(3436.14, 3437.16), (3438.20, 3438.96, {"emax": 3440.14}),  # What I'm working on for the last / two years is impatience.
                (3497.01, 3499.27),                  # My suitcase is broken, they have lost these things.
                (3488.15, 3489.17), (3489.65, 3490.03), (3490.55, 3491.55), (3492.51, 3493.35),  # These are the moments where / I have to / hold my wife's hand / no, relax.
                (3509.83, 3511.82, {"s": 3509.66}),                  # We got into a huge argument two years ago
                (3512.20, 3514.72),                  # and she was like, that's enough, I'm not putting up with this.
                (3517.12, 3518.00, {"emax": 3518.16}),  # but she was right.
                (3522.24, 3523.16, {"s": 3522.03}),                  # I took the decision right there.
                (3524.52, 3527.60)],                 # I am managing that and it improved like 80 percent.
        kw=["impatience.", "suitcase", "broken,", "lost", "wife's", "relax.", "huge", "argument", "enough,", "right.", "decision", "80", "percent."],
        emoji=[(3514.0, "angry"), (3527.6, "muscle")]),
    "sell": dict(hook=["WHY YOU CAN'T STAY", "IN LOVE FOREVER"], accent=[255, 120, 190], music="587.mp3",
        pieces=[(1057.14, 1057.76, {"e": 1058.62}), (1059.56, 1062.66, {"s": 1059.48}),  # (0.9 s pause cut)                  # In North America, we want to feel in love, this infatuation, this obsession,
                (1069.09, 1072.55, {"s": 1069.13}),  # We're really obsessed about maintaining this feeling.
                (1073.29, 1078.01),                  # Once you access this feeling, you want to maintain this feeling, but it's just not possible.
                (1080.99, 1083.13),                  # That's why you can make a lot of money when you sell love,
                (1083.55, 1087.51)],                 # because you say, no, I have a way to feel love all the time. It's like being young forever.
        kw=["love,", "infatuation,", "obsession,", "obsessed", "maintain", "possible.", "money", "love", "forever."],
        emoji=[(1078.0, "no"), (1083.2, "heart")]),
    "overshare": dict(hook=["OVERSHARING ON A DATE", "ISN'T INTIMACY"], accent=[80, 220, 200], music="595.mp3",
        pieces=[(2977.62, 2980.66),                  # It's not because you're talking about sexual stuff or about
                (2981.84, 2984.36),                  # your difficult childhood that it creates intimacy.
                (2993.22, 2996.70, {"emax": 2997.15}),  # It's a crutch. You want to create something but you don't have the right tool.
                (2999.07, 3001.26, {"smin": 2998.70}),  # Are we intimate now? No, we're not intimate.
                (3002.03, 3002.68),                  # I see what you're doing.
                (3015.71, 3017.99),                  # Men will compliment too much.
                (3020.39, 3022.15, {"emax": 3022.64})],  # It's an excuse. It's a manipulation process.
        fixes=[[2993.46, "CRUTCH."]], kw=["sexual", "childhood", "intimacy.", "CRUTCH.", "tool.", "intimate", "doing.", "compliment", "excuse.", "manipulation"],
        emoji=[(3001.0, "no"), (3021.3, "eyes")]),
    # ---- Dec 23 round: more clips from this (blue-set Pantelis) episode; every clip opens COLD on its most intense line
    "court": dict(hook=["SHE CALLED ME A PREDATOR", "SO I TOOK HER TO COURT"], accent=[255, 200, 40], music="595.mp3",
        pieces=[(579.47, 580.67), (590.77, 593.69), (597.11, 600.05),   # COLD OPEN: She says basically that / I'm some kind of predator that is abusing people / luring people and weak women inside my course
                (564.04, 564.73), (566.18, 567.64), (568.26, 569.47), (571.54, 572.30),  # There's a journalist / who is a psychologist also / and she has written like a paper / and it's basically defamation.  (newspaper name cut)
                (663.33, 672.55, {"emax": 673.10}),                      # So when you attack someone publicly ... you use your anger and your aggression to exclude ... a form of death.
                (694.55, 697.51),                                        # So I decided like this has to stop at a certain time.
                (710.37, 713.39),                                        # It's never going to go away. So at a certain point you need to stand up.
                (801.12, 807.54)],                                       # In the article she admits herself that she couldn't stop sleeping because she's thinking about my videos.
        kw=["predator", "abusing", "weak", "women", "journalist", "psychologist", "defamation.", "publicly,", "anger", "aggression", "death.", "cancel", "stop", "stand", "sleeping", "videos."],
        fixes=[[600.05, "course"]], emoji=[(569.0, "eyes"), (806.5, "joy")]),
    "danger": dict(hook=["ARE YOU SCARED A TRIBE", "WILL KILL YOU?"], accent=[255, 120, 40], music="595.mp3",
        pieces=[(258.88, 258.88), (259.98, 259.98), (261.78, 262.92),  # Nope, because I know humans, that's my job.
                (264.64, 266.20), (266.38, 267.32), (267.64, 267.86, {"e": 267.93}), (268.68, 269.52, {"s": 268.69}),  # ("good, you know, good nose" -> "a good nose") # I know what to do and what not to do. I know the danger thing. I have a good nose to see
                (273.72, 275.12, {"e": 275.64}), (277.20, 278.55, {"s": 277.21}),  # ("em... you know" 276.0-277.2 cut)                                       # just before they're plotting, or before a dangerous situation might occur.
                (278.82, 284.45, {"emax": 285.0}),                       # You can see that there are certain factors that, if they keep growing, this will be a bad situation.
                (326.67, 327.53), (329.51, 330.47), (331.25, 331.81, {"emax": 332.10}),   # What is dangerous is also the lack of services if something happens.
                (343.74, 348.72),                                        # No one says that they're really going to come pick you up, or helicopter or anything. So you're really on your own.
                (349.68, 353.68),                                        # What's scary, because anything can happen. You can get poisoned, can be bitten by something.
                (357.44, 360.62, {"e": 360.78}), (361.30, 361.82, {"s": 361.28, "emax": 362.10})],  # "you know" cut                     # I would say this is scarier than the human part. The human part, that's my job.
        kw=["Nope,", "humans,", "job.", "danger", "nose", "plotting,", "dangerous", "bad", "services", "helicopter", "own.", "scary,", "poisoned,", "bitten", "scarier"],
        fixes=[[275.12, "before a"]], emoji=[(262.5, "brain"), (352.5, "skull")]),
    "change": dict(hook=["YOUR PERSONALITY IS SET", "BY AGE 20"], accent=[120, 200, 255], music="587.mp3",
        pieces=[(1795.47, 1802.47),                                      # COLD OPEN: Your personality traits are crystallized around 18, 20 years old; you're gonna stick to the same five personality traits all the rest of your life.
                (1788.16, 1789.77, {"emax": 1790.10}),                   # First, we don't change much.
                (1821.61, 1833.85, {"emax": 1834.12}),                   # So for example, the Pantelis I'm looking at right now, in 40 years, it's gonna be you. There's no way, like, "I changed". No. It's gonna be Pantelis with some little different things.
                (1842.69, 1847.08, {"emax": 1847.60}),                   # Do we need to change much to get what we want? No.
                (1850.82, 1852.90), (1853.34, 1855.06),                  # But even the small changes are hard to do because you need to select what are the right change.
                (1856.50, 1861.86)],                                     # You need to actualize how to live it on a daily basis so it becomes a habit.
        kw=["personality", "crystallized", "18", "20", "life.", "change", "40", "years", "No.", "small", "hard", "habit."],
        fixes=[[1822.65, "Pantelis"], [1831.45, "Pantelis"]], emoji=[(1826.0, "joy"), (1847.0, "no")]),
    "bored": dict(hook=["IF YOU'RE BORED", "YOU CAN'T FALL IN LOVE"], accent=[255, 110, 160], music="587.mp3",
        pieces=[(2898.91, 2904.41),                                      # COLD OPEN: When you're bored, you cannot fall in love. You cannot feel anything. If you're bored, it's impossible.
                (2883.56, 2883.92),                                      # You need a mindset.
                (2892.16, 2892.98), (2893.64, 2895.20, {"emax": 2895.62}),                   # You're not hungry to really be open to something.
                (2907.73, 2907.73), (2908.81, 2909.43), (2910.17, 2911.25, {"e": 2911.50}), (2913.47, 2913.91), (2915.13, 2916.11),  # If you trigger some mystery, you don't know where this can go, you can feel more things.
                (2916.53, 2924.29),                                      # But most of the time people, for non-conscious and involuntary process, they shut themselves down so nothing can happen.
                (2924.89, 2926.59), (2927.29, 2928.66, {"e": 2929.05}), (2929.59, 2929.72)],  # And it feels like everybody is boring. But no, not everybody is boring.
        kw=["bored,", "love.", "anything.", "impossible.", "mindset.", "hungry", "open", "mystery,", "feel", "shut", "down", "boring.", "boring"],
        emoji=[(2901.0, "cry"), (2923.0, "flushed")]),
    # ---- Dec 23 (2): user "articulated a bit poorly ... jump straight into the moment, no mumbling" -> fluent full-sentence openers, few cuts
    "couple": dict(hook=["THE COUPLE", "DOESN'T EXIST"], accent=[255, 120, 190], music="587.mp3",
        pieces=[(1940.56, 1941.61), (1942.92, 1944.94, {"emax": 1945.60}),   # COLD OPEN: You are your own person. You're not a couple. The couple doesn't exist.
                (1947.79, 1948.41), (1949.31, 1952.39),                  # There's no third party that is called a couple. It's just this person, this person.
                (1952.97, 1958.71),                                      # There's some kind of interaction agreements and function between you two, but you need to have a vision of your future self.
                (1979.17, 1982.53, {"emax": 1982.65}),                   # And now you use the partnership to say, can you help me work on that?
                (2005.72, 2012.44),                                      # So now you have something that is exciting, it's more intimate, and you renew this feeling of love,
                (2013.58, 2023.40)],                                     # love happens only in uncertainty and in part of the unknown. So if your life is an adventure and your couple is an adventure, you will maintain this spark.
        kw=["own", "person.", "couple.", "couple", "exist.", "third", "vision", "future", "help", "exciting,", "intimate,", "love", "uncertainty", "unknown.", "adventure", "spark."],
        emoji=[(1944.5, "no"), (2022.8, "fire")]),
    "exclude": dict(hook=["NOT EVERYONE IS ALLOWED", "IN YOUR LOVE LIFE"], accent=[255, 200, 40], music="595.mp3",
        pieces=[(1487.48, 1487.48), (1488.88, 1489.64),                  # COLD OPEN: Selection is an exclusion process.
                (1491.56, 1495.64, {"emax": 1496.15}),                   # Most people don't want to hear that because exclusion is bad and everything, but we need exclusion
                (1496.30, 1500.16),                                      # because there are 9 billion people on the planet. Everyone's not allowed in my love life. That's crazy.  (host shots -> b-roll)
                (1501.55, 1510.09),                                      # So you need to be very good at excluding partners that are not good for you and to have a very precise criteria that might be good for you.
                (1539.35, 1540.19), (1540.67, 1541.89, {"emax": 1543.10}),  # ("like" cut)                   # You need a kick to say, okay, let's forget everything else.
                (1547.31, 1548.95, {"e": 1549.17}),                                    # That's the love. That's the falling in love.
                (1580.18, 1583.50, {"e": 1583.63}), (1584.72, 1587.78, {"s": 1584.64}),  # "like, you know" cut                                     # We're trying to say that the love must be extended as long as possible, but it's impossible.
                (1589.28, 1590.90)],                                     # The love is in the initial phase.
        kw=["Selection", "exclusion", "bad", "billion", "allowed", "love", "life.", "crazy.", "excluding", "precise", "kick", "forget", "falling", "impossible.", "initial"],
        emoji=[(1499.9, "eyes"), (1587.6, "no")],
        broll=[(3, 3, "4661.mp4", 1.0)]),
    "workshop": dict(hook=["1,000 PEOPLE SIGNED UP", "TO LEARN THE FIRST DATE"], accent=[80, 220, 200], music="595.mp3",
        pieces=[(2738.49, 2740.83), (2742.07, 2742.93), (2743.75, 2745.15),  # COLD OPEN: I created a workshop and there was like a thousand people that registered for that. Only the first date.
                (2719.64, 2722.64),                                      # So many people are like, I don't know what to do in the first date, especially guys.
                (2745.59, 2750.53, {"emax": 2751.12}),                   # What do you do? What do you talk about? Where do you look? Are you allowed to touch? When?
                (2753.75, 2756.05),                                      # The proximity, how do you get close?
                (2773.47, 2777.92, {"e": 2778.40}),                                    # Men have the pressure to seduce, to show their skills, to be selected.
                (2785.48, 2788.60, {"s": 2785.41, "emax": 2789.12})],                  # In nature, the male has to display what it has to offer.
        kw=["workshop", "thousand", "registered", "first", "date.", "guys.", "touch?", "When?", "proximity,", "close?", "pressure", "seduce,", "skills,", "selected.", "nature,", "display", "offer."],
        emoji=[(2740.5, "exploding"), (2749.9, "eyes")]),
    # ---- Dec 24: "more moments" (blue-set episode only); fluent cold opens, few cuts
    "hate": dict(w="hate_m", hook=["LOVE CAN TURN TO HATE", "VERY FAST"], accent=[255, 80, 80], music="595.mp3",
        pieces=[(1704.64, 1706.12, {"emax": 1706.60}),                  # COLD OPEN: Love can go to hate very fast.
                (1662.64, 1664.17),                                      # I'm a huge fan of falling in love,
                (1678.27, 1679.31),                                      # but we have to be careful.
                (1681.33, 1688.39),                                      # If you're trying to have a grasp only on this feeling, it's going to start being very anxious.
                (1691.53, 1694.79, {"emax": 1695.30}),                   # And disengagement will happen, and whoops, it can flip to hate.
                (2246.08, 2246.47, {"e": 2247.40}), (2248.99, 2259.03, {"s": 2248.95, "e": 2259.48}), (2260.73, 2266.68, {"s": 2260.68})],  # "that, uh" stutter + "you know" cut                                     # There's some characteristics that predict ... this person loves you now, but be careful, this can flip easily.
        kw=["hate", "fast.", "falling", "love", "careful.", "grasp", "anxious", "disengagement", "whoops", "flip", "passive", "-aggressive", "personality", "traits", "loves", "careful,", "easily"],
        emoji=[(1694.5, "skull"), (2266.3, "eyes")]),
    "self": dict(w="self_m", hook=["EVERYONE SAYS THEY'RE", "WORKING ON THEMSELVES"], accent=[255, 200, 40], music="587.mp3",
        pieces=[(2178.73, 2187.02),                                      # COLD OPEN: You like the idea of working on yourself. And when it's time to work on specific things, your brain says no, it's not me, it's not my problem.
                (2156.28, 2163.51),                                      # It's very hard to design a process where both people want to work on themselves very hard.
                (3382.32, 3386.52, {"emax": 3386.64}),                   # If the truth is I need to work on this, I need to work on this,
                (3391.36, 3395.15),                                      # the reality is that it is true. I should work on that.
                (3417.86, 3422.74),                                      # The better is your relationship, the easier it's gonna be to talk about these things and be open.
                (3424.22, 3429.56)],                                     # Good relationship and intimacy helps addressing these things, which helps to face your own things
        kw=["idea", "yourself.", "brain", "no,", "me,", "problem.", "hard", "both", "themselves", "truth", "work", "true.", "better", "easier", "open.", "intimacy", "face"],
        emoji=[(2186.0, "joy"), (3394.0, "brain")]),
    "trust": dict(hook=["TRUST IS JUST", "A PREDICTION"], accent=[120, 200, 255], music="587.mp3",
        pieces=[(3671.53, 3677.34), (3679.02, 3680.06),                  # COLD OPEN: If I trust you, it means that I have the faith that you're going to do what my brain predicts. So we must be on the same page.
                (3630.38, 3643.55),                                      # That's why communication skills are so important ... Because we're never seeing the same things.
                (3644.13, 3647.55, {"emax": 3648.12}),                   # And this is a simple thing. Imagine an abstract thing, a concept.
                (3659.89, 3663.35, {"emax": 3663.62}),                   # The more different you are with people, it's going to be harder to see the same things.
                (3680.74, 3684.78, {"emax": 3685.50})],                  # The more different you are with other people, the harder it is to synchronize behavior.
        kw=["trust", "faith", "brain", "predicts.", "same", "page.", "communication", "important", "never", "things.", "abstract", "different", "harder", "synchronize", "behavior."],
        emoji=[(3677.0, "brain"), (3643.0, "eyes")]),
    # ---- Dec 27: "quality over quantity, find more clips" (blue-set episode only)
    "tribes": dict(hook=["I VISIT REMOTE TRIBES", "TO STUDY HOW THEY LOVE"], accent=[255, 160, 60], music="587.mp3",
        pieces=[(879.72, 885.26, {"emax": 885.70}),                      # COLD OPEN: One of the goals why I'm going to see tribes is to see how men and women love each other.
                (887.28, 890.04, {"emax": 890.62}),                      # I like to understand the DNA of love.
                (901.01, 911.39, {"emax": 911.90}),                      # Different cultures have different ways to feel love, to use love, to conceptualize love, and it means different things for different people.
                (914.15, 919.33), (919.99, 922.09, {"emax": 922.55}),    # And we are in North America ... It's like the American dream, (you know cut) love is like ultimate happiness.
                (939.66, 940.82, {"emax": 941.10}),                      # There are different definitions of love.
                (944.64, 951.66, {"emax": 952.55})],                     # Is it obsession? Is it sexuality? Is it a relationship? Is it intimacy? Is it self-dedication? Is it admiration?
        kw=["tribes", "men", "women", "love", "DNA", "humanity", "cultures", "conceptualize", "America", "dream", "american", "ultimate", "happiness", "definitions", "obsession", "sexuality", "intimacy", "admiration"],
        emoji=[(889.5, "brain"), (921.5, "fire")]),
    "psych": dict(w="psych_m", hook=["WHAT I SAID 20 YEARS AGO", "IS NOW A PROBLEM"], accent=[255, 90, 90], music="595.mp3",
        pieces=[(495.78, 498.26),                                        # COLD OPEN: Psychology now is not like psychology 20 years ago.
                (499.60, 501.58), (503.62, 506.60),                     # Things that I was saying 20 years ago that didn't create a problem, now it's creating lots of problems.
                (507.11, 508.16, {"s": 507.05, "e": 508.46}), (509.32, 510.85, {"s": 509.16}),  # For example, if you start to | talk about differences between men and women  (0.7 s pause cut)
                (512.67, 514.77),                                        # here in Quebec, in Canada, it's going to be very difficult
                (515.33, 517.37), (519.63, 521.33, {"emax": 522.10}),   # because all these topics are taken as a hostage by activism.
                (534.25, 535.95, {"e": 536.36}), (537.83, 538.65), (540.05, 544.00, {"emax": 544.15}),  # "um" cut; "media position" is on the host shot   # The culture in Canada and in Quebec has put some people, some of these activists in position, in hierarchy position, power position, media position.
                (550.11, 551.51), (554.59, 559.25)],                     # They feel that they can just (you know cut) be violent and harass people that don't agree with what they believe.
        kw=["differences", "men", "women,", "difficult", "hostage", "activism.", "Psychology", "20", "problem,", "problems.", "activists", "hierarchy", "power", "media", "violent", "harass", "agree", "believe."],
        fixes=[], emoji=[(521.0, "eyes"), (556.5, "skull")]),
    "goal": dict(hook=["THE REAL GOAL", "OF A RELATIONSHIP"], accent=[255, 120, 190], music="587.mp3",
        pieces=[(1880.81, 1883.59, {"e": 1883.78}),                     # COLD OPEN: The goal of being a couple is to change a bit
                (1883.81, 1885.19, {"s": 1883.78}),                     # together, through challenges,  (host shot 1884.17-1885.67 -> b-roll)
                (1886.13, 1892.65),                                      # through suffering, through pain, through catastrophes of life, through discussions, through successes.
                (1894.73, 1895.81), (1897.35, 1901.09),                 # The partner in the | intimate relationship is the excuse to how do I calibrate my right behavior  ("love and the love relationship" restart cut)
                (1902.77, 1904.71),                                      # how must I tweak some things for the future.  ("and how" stutter cut)
                (1907.47, 1911.67),                                      # It's not because your partner asked you, it's because the partnership creates
                (1917.49, 1918.54),                                      # the need for this to change.  ("like the obvious, uh, terrain for, for this" cut; host shot -> b-roll)
                (1930.18, 1931.96),                                      # But also, you have to have a vision of yourself.
                (1933.60, 1935.30), (1937.00, 1937.64)],                 # People say yeah I'm gonna do that for the relationship. | You also want to be better.
        kw=["goal", "couple", "change", "together,", "challenges", "suffering", "pain", "catastrophes", "successes", "partner", "excuse", "calibrate", "tweak", "future", "asked", "need", "vision", "better"],
        fixes=[], broll=[(1, 1, "939.mp4", 1.0), (7, 7, "44495.mp4", 1.0)], broll_min_t=2.5),  # b-roll at 3.0 s covers the host shot
    "build": dict(hook=["NOBODY TALKS ABOUT", "THE BUILDING PART"], accent=[255, 200, 40], music="595.mp3",
        pieces=[(1616.57, 1621.03),                                      # COLD OPEN: We're not talking about the building part. We're talking about finding the one.
                (1597.92, 1599.38),                                      # The building process is the relationship.
                (1602.54, 1603.26),                                      # It's building intimacy.
                (1607.66, 1607.98), (1608.83, 1614.73),                 # Love? No. | It's an instinctive selection process to make you choose to build.  ("it's an" stutter cut; host shot -> b-roll)
                (1630.97, 1632.07),                                      # Building requires skills.
                (1635.15, 1635.15, {"e": 1636.00}), (1636.09, 1642.79, {"s": 1636.00}),  # b-roll over "skills. Sacrifices," (host shot ends 1635.17, word starts 1635.08)                 # Sacrifices, communication skills, psychological skills, self-awareness, common goals, sharing values, adjusting all kinds of things.  ("and sacrifice" restart = host shot, cut)
                (1644.43, 1646.58, {"emax": 1647.15})],                 # That's the beginning of the expedition, of the adventure.
        kw=["building", "finding", "one.", "relationship.", "intimacy.", "Love", "instinctive", "selection", "build.", "skills.", "Sacrifices,", "communication", "psychological", "self", "goals,", "values,", "expedition,", "adventure."],
        fixes=[], broll=[(3, 4, "4664.mp4", 1.0), (5, 6, "4624.mp4", 1.0)]),
}
