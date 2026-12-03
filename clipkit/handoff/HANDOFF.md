# HANDOFF: read this first in a new chat (state as of Dec 3)

Read in this order: this file, then `../PLAYBOOK.md` (all lessons, including "What actually worked"), `../STYLE.md`
and `../RETENTION_PLAN.md`. Then run `../setup.sh`.

## How the pipeline works (tools in clipkit/)
- `render.py` = the renderer (called make3.py in the old session). `editor.py` = its helper (old name: make.py, also
  copied here). Run: `python3 render.py spec.json`.
- Whole-episode transcript: `handoff/fulltx2.py SRC OUTDIR`. Word timings for a range: `CLIP_SRC=... python3 -I
  handoff/tx.py name START END`, then `python3 -I align.py SRC name.words.json name.aligned.json`.
- Listen-check an edit before rendering: `python3 -I audition.py SRC '[[a,b],[c,d]]'`.
  It prints the words heard plus any dead air.
- After rendering:
  - `verify.py spec.json`: read the FULL verbatim line, not just the match %.
  - `cutcheck.py spec.json out.mp4.edl.json`: flags cuts made on loud audio (chopped words).
- `epspec.py specs.json` builds specs from a list (the template is any finished spec in handoff/specs).
- Free assets: Mixkit stock video `https://assets.mixkit.co/videos/{id}/{id}-1080.mp4` (720/360 if missing); IDs come
  from tag pages `https://mixkit.co/free-stock-video/<tag>/`.

## CURRENT TASK: First Press podcast (4 episodes, Zoom 3-panel grid, 24 fps, 1920x1080)
Downloads (dl=1):
- Ethan: https://www.dropbox.com/scl/fo/1g0993z4mi4iroytwkns9/AKJ-y94K6H5VUMMwruTTflM/Ethan%20Arpi%20Episode.mp4?rlkey=u89u6s8z00l4zcsq3874kyf3i&st=fslklwd0&dl=1
- Jake: https://www.dropbox.com/scl/fo/1g0993z4mi4iroytwkns9/AFK3zv9gcHoOEZTfom1LO2g/Jake%20Episode.mp4?rlkey=u89u6s8z00l4zcsq3874kyf3i&st=s01ryn41&dl=1
- Lauren: https://www.dropbox.com/scl/fo/1g0993z4mi4iroytwkns9/AMP6UGB9PAko_rU3DUGv5GE/Lauren%20Episode.mp4?rlkey=u89u6s8z00l4zcsq3874kyf3i&st=vn1ebm2f&dl=1
- Willie: https://www.dropbox.com/scl/fo/1g0993z4mi4iroytwkns9/AO0KVt6TeUuKpk1EaoGfvh0/Willie%20Episode.mp4?rlkey=u89u6s8z00l4zcsq3874kyf3i&st=gx6af38k&dl=1

Full transcripts are already in `handoff/transcripts/` (timestamps in seconds).

Panels (crop the TALKING person's panel into its own file with ffmpeg, then render from it):
- Left: `crop=618:800:4:4`. Middle: `crop=616:800:652:4`. Right: `crop=618:800:1298:4`.
- Guests: Ethan = right, Jake = middle, Lauren = right, Willie = right.
- Hosts: Josh (glasses or cap) = left, Madeline = middle; in Jake's episode Madeline is on the right.

Previous batch (8 clips; specs in handoff/specs): e1_google, e2_dogs, j1_steel, j3_prompts, l1_donor, l3_needle, w1_sold,
w2_rich.

### User feedback on that batch (Dec 3): FIX ALL OF THIS
1. **"Smushed" jitter:** the face and frame slowly squash and come back.
   - Root cause: compose_fit squashed the aspect ratio when pulling back (min_fit 0.55 on small webcam panels), with a
     different amount per cut.
   - Fixed in render.py on Dec 3 (the "KEEP ASPECT" line). Re-check visually: no squash, no size change between cuts.
2. **Still cutting off some words**, especially in clip 1 (Ethan, which ran with fix_edges:false).
   - Audition every cut. Watch for words glued together, where no cut is clean.
   - Prefer cutting at real silences, even if it keeps a filler, over chopping a word.
   - Run cutcheck and listen around every flagged edge.
3. **Captions too low:** bring them up toward the middle of the screen (CAP_GOAL in render.py is 1220; aim ~1050).
   - The face then has to sit higher and smaller (min_fit), so the captions stay under the chin and never on the face.
4. **Moments:** "some are okay, some are pretty bad."
   - Go back through all 4 transcripts and find better ones: big numbers, big money, emotion, big situations, a founder
     revealing something.
   - Quality over quantity (0 clips is fine; never a set number).
   - The user liked the direction but wants stronger picks.
   - Candidates seen but not used:
     - Lauren: "1 in 3 women over 40 doing IVF use an egg donor… jaw drops" (~1526-1580). AOC freezing her eggs (~1601-1712, political).
     - Jake: AI trashing brands using their own website, plus the insurance company doc (~1797-1923).
     - Willie: "SaaS company today… 10 competitors in a week" (~1576-1589). "Investors who never operated have no idea they don't know what they're talking about" (~453-469).
     - Ethan: "$100,000 of purchases a day from a Reddit comment" (~1922-1931, secondhand). "Wiped out your whole database" (~2500-2508).
5. Keep: the bing on frame 1, short person+conflict titles (white/black or a varied accent colour per clip), sad piano
   for emotional clips, B-roll cards that fade out, no name tags, 15-35 s, and delivery as one batch per podcast.

## Other campaigns (done)
- iTrustCapital (requirements: Notion page, saved in the PLAYBOOK). Final "best 5" were delivered. Specs f1-f5 are in
  handoff/specs.
- NFL / Stephen Garcia clips were the best performers: about 70% viewed vs swiped and 80-90% watched. Copy that formula.
