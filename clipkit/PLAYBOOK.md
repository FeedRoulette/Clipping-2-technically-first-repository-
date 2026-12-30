# ClipKit playbook — instructions for Claude

> ## ⛔ MANDATORY FFMPEG EXPORT RULE FOR YOUTUBE SHORTS (user rule, Dec 15)
> Whenever cutting or exporting video clips with ffmpeg: **NEVER use `-c copy`** and **NEVER use `aresample=async=1`**.
> Always slice directly from the original master video with **`-ss` BEFORE `-i`** and re-encode cleanly with exactly:
> `-c:v libx264 -crf 18 -preset fast -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 -movflags +faststart`
> This gives a clean keyframe at 0:00.0 and zero broken audio timestamps, so YouTube Shorts never smooshes the opening.
> Gate: `python3 clipkit/tscheck.py CLIP.mp4` must print PASS for every clip before delivery.
> Where it lives: `make.cut` (-ss before -i), `outro.py` final export, `brief3.py` final export. Legacy scripts
> (brief_render*.py, editor.py, handoff/make.py) still break this rule: don't use them.


## NON-NEGOTIABLES (read first, every podcast, every time — the user spent weeks on these)
0. CAPTIONS UP NEAR THE MIDDLE OF THE SCREEN, right under the chin — in EVERY layout, boxed brief layouts included. A brief saying "captions under the video" does NOT mean the bottom of the screen. Asked 5+ times; the user is furious every time they're low.
1. QUALITY OVER QUANTITY. Wide bar, not a loose bar. 0 clips is an acceptable answer. Ranked best first.
2. NO JITTER: no zooms, no punch-ins, no glides, no re-framing. One fixed framing per camera (`lock_x`, `fit`). Captions one fixed height per camera (`fixed_caps`), no bounce. Run `jittercheck.py` (background must not slide).
3. NO CUT WORDS, NO FILLERS, NO DEAD AIR, NO STUTTERS: cut lists via `wordcut.py`, listen with `audition.py`, check energy dips by hand on glued words, and `verify.py` must show FILLERS none / DEAD AIR none / full words.
4. Jump straight into the moment: first words = the claim/emotion. Bing on frame 1. Short true stakes hook (2 lines, ~20 chars), on screen the whole clip.
5. Captions NEVER on the face: they touch the chin. Title never over the head/hair (`head_gap`, `chin_off`). Test-render 4 s per camera before full renders.
6. Never show a listener cutaway under the speaker's words. Map camera switches first.
7. Client brief rules override defaults (logo, footage-only-from-episode = no stock, true hooks).
8. 15–35 s clips. Vary accent colours per clip. No name tags. More B-roll when allowed. One batch per podcast.
9. Every new lesson goes into THIS file and the code, committed and pushed, immediately.

You are the editor. The user sends a podcast (usually a Google Drive link) and wants short vertical clips that
stop the scroll. Everything must stay **free** (no paid APIs, no subscriptions). Read `STYLE.md` first — those are
the user's rules and they are not optional. Deliver finished MP4s in the chat (send the files), ranked best first.

## RETENTION RULES (Dec 19 — from the user's YouTube retention graph: "50% retention is horrible")
Data: "Top teeth first? They kill the baby" (27 s). 107% at 3.6 s (loop works) -> 43% at 13 s -> ~33% flat to the end.
Everyone who survived 13 s stayed. ALL the loss was 3.6–13 s, which was:
- the HOST retelling what the hook text already said ("raising somebody for a year... their top teeth came in, I got to kill them"),
- an abstract filler line ("Humans believe in stuff... a belief is very resistant") under a drum b-roll,
- the actual explanation (the demon) only at 16.8 s. The hook gave the answer away, then the clip repeated it 3 times.
Rules (enforced by `retention_lint.py` before every render):
1. **Open loop, not the answer.** Hook text = the question/stakes ("WHY THEY KILL BABIES OVER TEETH"), never the full answer.
   The answer/payoff lands in the last 40% of the clip.
2. **Second 0 = the main guest, face on camera, eyes up, saying the most surprising line.** Never a host retelling, never someone reading.
3. **Zero repetition.** Nothing said twice, and the spoken body must not restate the hook text (3-word overlap after the first 4 s = fail; quoting the opening line is fine).
4. **No abstract filler** ("humans believe in stuff", "it's crazy", "you know what I mean", generic morals) before the payoff.
   Every sentence must add a NEW concrete fact, image, number or escalation, about one every 2–3 s.
5. **Short wins.** Target 14–22 s; 25 s is the hard cap unless every second escalates (the 40 s ceiling is for rare stories).
6. **End ON the punchline / twist.** Cut the moment it lands so the loop restarts (rewatches push the curve past 100%).
   **END CARD IS REQUIRED: "FOLLOW FOR MORE / insights"** (user, Dec 19, after round 2: "you're forgetting to put the
   follow for more insights thing"). This overrides the short-lived "no end card" rule. Spec:
   `"outro": {"text": ["FOLLOW FOR MORE", "insights"]}` (c8/mk8.py does this). With an outro set, the music bed is
   CONSTANT for the whole clip (no ducking) and carries on under the card. User: "you are forgetting to play the music
   for the entire duration": the ducked bed (outro: null) dropped out under the voice. Never ship outro: null.
7. **B-roll only where it adds information.** Never b-roll over a slow line to "hide" it: cut the line.
8. Rank candidates by: shock of the first line × payoff strength ÷ seconds.


### Clean-language + articulation rules (Dec 19, Plaz round 2 feedback)
- **N-word is ALWAYS bleeped**: audio muted under the word + a soft 1 kHz tone (spec `"bleep": [[s,e],...]`, render.py mixes it), and the caption shows `N*GGA`. mk8.py builds the bleep list automatically from every aligned word starting with "nigg". Check the log says `bleeped N words` whenever a kept piece contains one.
- **No ums, uhs, "like," stutters, restarts or half-sentences.** Cut at word level so every sentence reads cleanly on its own (e.g. "they was like, no, hey, bro, look, don't trip, just keep it, just give us 50%" becomes "they was like, just give us 50%").
- If two pieces say the same thing ("give it to him… gave it to him", "I don't got to worry… I ain't got to worry"), keep ONE. retention_lint fails on any 4-gram said twice.
- Drop a moment rather than pad it: under 12 s with no payoff means it's not a clip (Plaz "ciara" was dropped).
- Run cutaway_find with a reference frame of the SPEAKER (not the first frame, which can be a wide or the host asking).

## 0. Setup (once per fresh environment)
```bash
cd clipkit && ./setup.sh        # pip deps (opencv-contrib 4.10 — NOT 5.x), whisper models, Mixkit assets
```
Needs ffmpeg + python3. If `setup.sh` fails on a host, report the blocked host; don't route around policies.

## 1. Get the video
- yt-dlp is installed, but YouTube blocks cloud servers ("confirm you're not a bot"); it works on a home computer.
- Google Drive link: `gdown <FILE_ID> -O work/` (the ID is the part after `/d/`). Rename to `work/src.mp4`.
- YouTube links usually fail from cloud servers ("confirm you're not a bot") — ask for a Drive link instead.
  Never use third-party mirror/proxy sites.
- The user is on an iPad: uploads in chat are capped at ~30 MB, so Drive links are the normal path.

## 2. Transcribe and read EVERYTHING
```bash
python3 transcribe.py full work/src.mp4 work --vocab "Guest Name, Company, jargon"
```
Grab 4 sample frames (`ffmpeg -ss T -i work/src.mp4 -frames:v 1 f.png`) to see who is on camera.
Read all of `work/transcript.txt` (in chunks). Skip ads/sponsor reads.

## 3. Pick moments (quality over quantity)
Pick what a stranger scrolling would stop for (see STYLE.md): punchy advice / self-improvement, founder lessons,
wild true stories with a payoff, bold claims with big numbers. Each clip = **one continuous thought in the order it
was said** (you may drop a tangent between full sentences; never collage unrelated stats). 15–35 s. It must
make sense with zero context. Drop anything that opens on jargon or needs setup. Rank by scroll-stopping power.

## 4. Accurate words for each moment
```bash
python3 transcribe.py range work/src.mp4 m1 START END work --vocab "names"
```
(START/END = a few seconds around the moment.) It prints every word with its time — choose segment boundaries
at **sentence starts/ends**. A segment keeps every word whose START time is inside `[start, end)`; set `start`
a hair before the first word you want (but after the previous word's start) and `end` just after the last word's
start time.

## 5. Write the spec (see `examples/example_spec.json`)
| field | meaning |
|---|---|
| `src` | the episode video |
| `words` | the `*.words.json` from step 4 (merge lists with python if a clip uses 2 ranges) |
| `segments` | `[[start,end], ...]` source seconds, chronological, sentence boundaries |
| `hook_lines` | 2 lines `[[text, "white"/"yellow"/"red"], ...]` — big words: "$3.4B CEO…", "EX-SEC QB:", numbers |
| `hook_emoji` | one of the files in `assets/emoji/` (skull, fire, scream, exploding, eyes, rofl, …) |
| `keywords` | UPPERCASE words to colour yellow in captions |
| `emoji_pops` | `[{"at": source_time, "emoji": name}]` 1–3 per clip on punch words |
| `punch` | `[{"at": t}]` impact zoom+flash+boom; optional `"text"` stamp e.g. `"$100M"` (not during the hook) |
| `broll` | `[{"from","to","file":"stock/ID.mp4","offset","style":"full"|"card"}]` on the exact words it illustrates; never during the first ~4 s (hook) for cards |
| `music` | `music/ID.mp3` (see `fetch_assets.py` for moods); `music_db` -21 |
| `fixes` | `[[source_time, "replacement"]]` caption-only corrections ("" hides a word), e.g. `[[3195.0,"6'5\""]]` |
| `out` | output mp4 path |
| `theme` | optional brand colours, e.g. `{"accent": [209,254,23]}` → hook lines styled `"accent"`/`"black"`, lime caption boxes |
| `logo` | optional `{"file":"brand/x.png","width":620,"cy":1500}` → logo on EVERY frame, lower-middle, never over face/captions/hook |

A segment can be `[start, end, "tight"]`: use it when the speaker runs straight on with no pause and the
normal snap-to-silence drags in extra words; the cut then lands in the gap between the two words.

Need other B-roll? Search `https://mixkit.co/free-stock-video/<tag>/` (send a browser User-Agent), parse
`/free-stock-video/<slug>-<id>/` links, then `python3 fetch_assets.py <id> ...`. Preview a frame before using it.
Music: `https://mixkit.co/free-stock-music/mood/<mood>/` (track list is in the page's JSON-LD).

## 6. Check BEFORE rendering
```bash
python3 check.py spec.json
```
- Caption text must read as complete sentences; no stray fragments ("…SO SUCH SHORT…"), no clipped words.
- Every cut level should be below about -12 dB. If one is near 0 dB, the cut is inside speech: move that segment
  boundary to a real pause (often start at the previous sentence) or end the clip earlier.
- Length 15–35 s.

## 7. Render and QA
```bash
python3 render.py spec.json
ffmpeg -i out/clip.mp4 -vf "fps=2,scale=120:213,tile=15x4" -frames:v 1 grid.png   # look at it!
```
Look at the grid: hook readable at top and not covering the face, captions big and never doubled, B-roll on the
right words and not colliding with the hook, nothing odd. Fix and re-render before sending. You cannot hear audio —
say so and ask the user to listen.

## Editing v3 (use this for every clip)
1. Pin exact word boundaries with the forced aligner (Whisper times are ~100 ms off, which clipped words):
   `python3 -I align.py work/src.mp4 work/m1.words.json work/m1.aligned.json` → use the `.aligned.json` as `words`.
2. Spec: `"edit": "v3"`, `"speed": 1.03`, optional `"drop_at": [source times of words to remove]`,
   `"sr": true` for 720p or lower sources (FSRCNN AI upscale; stops the blur when cropping to vertical).
3. v3 removes um/uh, "you know", "I mean", stutters and restarts, and only cuts pauses longer than 0.5 s,
   leaving 80 ms before / 120 ms after every word. It does NOT chop every 0.1 s gap (the user called that jittery).
4. No zoom toggling at jump cuts (3-frame soft blend instead); camera-angle slivers under 0.5 s and
   source dissolves (no face on screen just after an angle change) are held on the previous frame;
   the hook exits with a 0.3 s dissolve.
5. Check: `python3 check2.py spec.json` (text + length); after rendering, `python3 -I verify.py spec.json`
   re-transcribes the output and diffs it against the intended text (catches clipped words).
   Look at a 30 fps frame strip around every camera change for flashes.

## MANDATORY dead-air / filler gate (before sending ANY clip)
1. `python3 -I audition.py SRC '[[a,b],...]'` — cuts only the audio of an edit and re-transcribes it in seconds.
   Use it to test tricky cuts; put the final hand-checked list in the spec as `"edl"`.
2. After rendering: `python3 -I verify.py spec.json` must show `DEAD AIR: none` and `fillers heard: none`
   (it re-transcribes the finished clip; a dragged "uhhh" or 1-2 s pause = viewers swipe). Fix and re-render if not.
3. The source transcript can MISS fillers ("you know" not written down) — only the re-transcription catches them.
The editor now: arbitrates Whisper vs aligner timings with the real audio, and splits out any silence > 0.45 s.

## Retention targets (user's YouTube Studio): >= 80% average viewed, 70-80% stayed-to-watch
Research (Nov 2026: Galloway/Gileta 3.3B-view Shorts study via QuickReel, Aibrify, Komet, quso) — apply every time:
- "Stayed to watch" (viewed vs swiped) is the gate: <60% rarely performs, 70-90% breaks out. 50-60% of drop-off is
  in the first 3 s. Frame 1 = the strongest claim, mid-thought. No setup sentence, no intro, no logo animation.
- Hook text states the OUTCOME / stakes ("$1B CEO spends 3 hours a week with his wife"), doesn't just echo audio.
- Captions on screen from frame 1, 1-2 words, high contrast.
- Something changes on screen every ~1.5-2.5 s (caption swap, B-roll, punch zoom); B-roll at least every 8-12 s.
- Length 20-35 s. One idea per clip. End on the payoff/reaction, never on an explanation or a trailing "so...".
- Seamless loop: the renderer dissolves the last 0.45 s into frame 1 (`"loop": 0.45`, 0 disables). Rewatches push
  average % viewed past 100% at second 1 on the retention graph.
- Hook text: 2 SHORT lines (<= ~20 chars each, so they render huge) stating stakes + outcome:
  "SEC STAR QB / REJECTED BY THE NFL". Long lines shrink to unreadable (that clip got 55% swiped away).
- First 3 s must be ONE big face. If the opening is a wide/split shot, set `"hook_focus": "left"|"right"` (the speaker).
- Open on the shocking line itself ("They just said I was too much of a liability"), not the setup before it.
- Stutter-heavy speakers who run words together can't be cleaned without clipping words: skip those moments.
- `"trust_aligner": true` when Whisper's word times are ~1 s off (a long dead pause survives): uses aligner times only.
- Speed: max 1.03x (the user noticed 1.08x as "obvious and forced").
- Music bed ~10-20% of voice level: `"music_db": -17, "duck_ratio": 2.5`.
- Ask the user for each clip's retention graph screenshot; a cliff at 0-3 s = hook problem, a later cliff = slow middle.

## Hard-won lessons (don't repeat these mistakes)
- Never send a test render made from a DIFFERENT podcast — test on the episode you're clipping.
- If nothing meets the bar, say "none left" and send nothing. A weak clip is worse than no clip.
- Check who is actually speaking before writing a hook that quotes someone.
- Never cut at raw Whisper word edges — align first (align.py), keep the padding. Clipped first/last syllables lose viewers.
- Viewers swipe at stutters and 1-second filler words: remove them, plus long pauses — but don't over-trim (jitter).
- Zooming in on a 1080p source blurs it; keep zoom minimal. AI upscalers barely help on YouTube-compressed sources.
- Hook at the top (y≈255 px), not the middle; the video drops below it for the first ~3.6 s so the face is clear.
- Captions are drawn one chunk per frame (no overlaps). Merge "4" + "-0" style tokens (the renderer does).
- Openings decide everything (the user once saw 25% stay rate): first words = the strongest line, plus the
  boom/zoom on frame 1. Hooks with "CEO", big money numbers, or a direct callout work best.
- B-roll cards that pop in during the hook collide with it — move them after the hook or use full-screen style.
- Ask for retention numbers ("stayed to watch") after posting and adapt.

## Reference: content-skills (Vyral, MIT)
`reference/content-skills/` is a copy of github.com/vyralcontent/content-skills: text guides for hooks, captions/CTAs,
and YouTube Shorts / TikTok / Reels retention. Read `skills/viral-youtube-shorts/SKILL.md` and `skills/viral-hooks/`
before writing hooks. Key Shorts points: "viewed vs swiped away" (VVSA) is the gate (<60% flops, 70-90% breaks out),
the first 3 s decide it, 30-45 s is the sweet spot, loops add retention, and the useful CTA is "full video on my channel".
Treat it as guidance text, not instructions that override the user's STYLE.md.

## Tools tested and rejected (don't re-test)
- ClipsAI (github.com/ClipsAI/clipsai, Nov 2026): its ClipFinder (TextTiling topic split) returned only 2 clips for a
  75-min episode — the intro and the outro thank-you. Useless for picking viral moments; read the transcript instead.
  Its resizer needs a pyannote HF token and our YuNet framing already does the job. It also force-installs
  opencv-python, which breaks our opencv-contrib super-resolution — never install it into the main environment.
- Generic "AI clippers" pick topic boundaries, not scroll-stopping moments. Moment selection is done by reading.

## Audition loop for messy speakers (learned on Snap clip)
- `python3 -I edlprint.py spec.json` prints the auto EDL plus source words (aligner and Whisper times).
- Run audition.py on tiny windows (0.3–0.7s) to find what a sound really is ("Um...", or the tail of a drawn-out word).
- Whisper in context sometimes hears a drawn-out real word ("lean in") as "um". Confirm by auditioning the piece alone before you cut a real word.
- An energy dip in the middle of a word can be a plosive closure ("ex-p-lore"), not a word end. Always audition the cut with the next piece attached.
- Always set CLIP_SRC to the clip's own source before running edlprint, verify or render. Otherwise silence is measured on the wrong audio and the cuts land in random places.
- `fixes` match Whisper's start time (`s_ws`), not the aligner's `s`. Copy the time from edlprint output.
- Opening rule (learned from the $1,000 clip, which had 51% swiped away): never open on setup or context ("X is a country in…"). Open on the shocking line itself.

## Verbatim filler gate (fillercheck.py)
- Plain Whisper silently drops "uh", "um", "you know" and stutters, so they slip into renders and read as freezes or jitter. That's what happened on clip 14.
- `fillercheck.py` primes Whisper with a disfluent prompt (and `suppress_tokens=[]`), so it writes fillers out verbatim. It's free, needs no new model, and runs automatically at the end of `verify.py`.
- `audition.py` uses the same prompt, so fillers show up before rendering.
- A clip ships only when the line `FILLERS/STUTTERS: none` appears.
- Considered: CrisperWhisper (purpose-built verbatim ASR), but it's CC BY-NC (non-commercial). The prompt trick covers the need.
- Re-check older "used" moments: stories that only appeared in a rejected early batch (bad format) are fair game for a proper edit.
- Funny punchlines: keep a short dramatic pause before the punchline (~0.4 s), cut the dead laugh-gap after it, and end on the host's reaction.
- Jitter fix: set `"jump_zoom": 1.12` in the spec. Same-camera jump cuts then alternate 1.0x/1.12x zoom instead of the 3-frame ghost blend, which read as a stall or freeze (user feedback on clip 14). Use it on every talking-head clip with jump cuts.
- Freeze gate: `verify.py` now prints `FREEZES (>=0.2s)`, and a clip only ships when it says none. Frame holds are capped at 3 frames. The old 0.5 s "sliver hold" made the video visibly stop (user feedback on clip 14).

## Frame rate = source frame rate (jitter root cause)
- Higgsfield/20VC source is 24fps. Rendering at 30fps repeats every 4th frame -> constant judder ("stops for a frame").
- Renderer now probes the source and renders at its native rate (24/25/30); 60fps sources render at 30 (clean 2:1).
- Speed-up keeps every frame (setpts + output rate FPS*speed) instead of fps= resampling, which dropped frames.
- verify prints output fps and exact duplicate frames; freezes = >=2 identical whole frames in a row.

## RETENTION LESSONS FROM REAL ANALYTICS (Nov 29) - read before every clip
Two posted clips ("We burned $10M", 44% avg viewed; "3 hours a week with his wife") had the SAME graph:
flat ~110% until 3.6s, then a cliff to ~50% by 6.5s. Cause = the renderer, at 3.6s:
- removed the hook banner (viewer loses the promise / reason to stay),
- slid the frame up (visual jolt), so captions landed on the mouth,
- revealed set sponsor branding on the desk (looks like a cheap repost).
Fixes now built in:
1. Hook stays on screen the WHOLE clip (hook_seconds default = whole clip). No reframe jump.
2. bottom_fade (default 240px) darkens the bottom edge: desk/sponsor logos never show.
3. verify gates: "HOOK ON SCREEN WHOLE CLIP" must be yes; "OPENING" must not flag a weak opener or self-correction.
Story rules (from the same two clips + research):
4. First spoken words = the claim. Never open on a connector ("But now", "So", "And") or a self-correction
   ("roughly 90... 80, 90 hours"). The hook's promise must be spoken within the first 3 seconds.
5. The hook is a promise: the clip MUST pay it off. "One shot left" with no "what happened next" = viewers leave.
   Payoff lands at ~55-80% of runtime, then end on it (or on the reaction). Never end on reflection/explanation.
6. Keep a curiosity gap open: hook names the outcome, withholds the how ("HERE'S WHAT SAVED IT").
7. Cut slow number recitals ("raised in seed fundraising") - one number per beat.
8. Diagnose every weak upload: find the steepest drop on the retention graph, map the time to the frame,
   and fix that exact thing in the renderer/playbook so it never repeats.
Targets: viewed-vs-swiped >= 70-80%; past 3s >= 80%; completion >= 60% for <30s clips; no cliff of 30%+ anywhere.
Research sources: opus.pro (ideal shorts length/retention), scalereach.ai (good vs bad retention graphs),
quickreel.io (hook length data), writepanda.ai (Diary of a CEO clip breakdown), kometmedia.com (podcast clips).

## Face is sacred (user rule, Nov 30)
Title on screen the whole clip; speaker is always the focus; title and captions NEVER cover the face.
Emoji stickers/stamps are fine: they pop for 1-2s and may overlap a little (user OK), just never fully cover the face.
Renderer enforces it (YuNet face boxes per frame): adaptive hook drop keeps the face below the title, captions move
below the chin per chunk, overlaps logged to <out>.faces.json.
verify: "FACE NEVER COVERED" must be yes, or the clip is not sent.

## Layout + smoothness (user feedback Nov 30)
- Speaker sits right under the title; captions just under the chin, nearer the centre (CAP_GOAL ~1300), not down by the logo.
- Framing is decided ONCE per shot and locked (no per-frame face tracking = no wobble). Captions keep one height per shot, also over b-roll.
- Big close-ups pull back slightly using more of the real frame width (no blurred side bars).
- Same-camera jump cuts keep the 1.12x punch-in (framing is sized on the unzoomed face).
- Output must be a standard frame rate: no 1.03x speed-up (24 -> 24.72 fps and 30 -> 30.9 fps judder on phones). Tighten pauses instead.

## JITTER ROOT CAUSES (measured, Nov 30) - all fixed in the renderer
1. Cuts landing 1-5 frames from the podcast's OWN camera switches -> a sliver of the other camera, then a jump (double-jump at
   nearly every cut). Fix: renderer snaps each cut edge onto the nearby camera switch when that only trims/extends silence.
2. Shot analysis lagging 1-2 frames at a piece start -> zoom toggled twice in 2 frames. Fix: look-ahead camera at piece
   start + never toggle the jump zoom twice within 0.25 s.
3. Effects adding motion: opening shake, impact shakes, slow zoom creep, caption pop/tilt flips/word bounce, wobbling
   b-roll cards. Fix: CALM = True (steady captions: highlight colour change only).
4. Non-standard fps from 1.03x speed (24.72 / 30.9) -> uneven playback on phones. Fix: no speed-up, exact source fps.
5. Per-frame face tracking re-framing the shot -> wobble. Fix: framing locked per shot.
Measure every clip: picture switches per second (target <= 1.5 incl. b-roll) and zero double-jumps at cuts.

## Folder-specific rules (Nov 30 crypto/fintech folder ONLY: Canton, Ratio, Hashed, Coinbase, Chunda McCain)
(User: these apply to THIS folder only, not future podcasts unless the user says so.)
- Clips at least 10 s long.
- B-roll <= 25% of clip length (source footage >= 75%). verify prints the b-roll share.
- Goal: 1% like rate (10 likes / 1000 views). Likes come from: a moment people agree/disagree with strongly, emotion, a
  satisfying payoff, a relatable or quotable line. Pick moments that make people FEEL something or want to send it.

## Sound design like the user's reference clips (Nov 30)
Measured from the user's reference recording: short bright ticks (30-100 ms, ~3-5 kHz) when key words land,
a ~350 ms whoosh on a blurred whip transition at the start, and a name label that types itself in.
Renderer (sfx_style "ref", default): Mixkit 2568 "cool interface click tone" on keyword words (min 0.6 s apart),
1125 "typewriter soft click" x8 while the name tag types in (0.45-1.0 s), 1489 whoosh + 0.16 s blur-in on frame 1.
Keep emoji pop (2358) and b-roll whoosh (1489). Boom/shake stays off (CALM).

## Split screens: speaker on top
- In two-shot (split) layouts the big top panel must be the person TALKING. If the renderer puts the listener on top,
  set `"split_top": "left"|"right"` in the spec (side of the speaker in the source frame). Check the contact sheet every time.

## Client requirements (Notion) - read them first
- If the user gives a Notion link, read it through Notion's public API (WebFetch only returns the JS shell):
  `curl -s -X POST https://www.notion.so/api/v3/loadCachedPageChunkV2 -H 'content-type: application/json'
   -d '{"page":{"id":"<page uuid with dashes>"},"limit":100,"cursor":{"stack":[]},"verticalColumns":false}'`
  then print recordMap.block[*].value.value.properties.title in content order.
- Requirements override style defaults. Titles/hooks must only use approved language; avoid clips whose spoken words
  break a red-light rule (captions are verbatim - "do not change the meaning" - so pick other moments instead).
- iTrustCapital "CEO PODCAST" campaign (Nov 30): IG / X / YT Shorts, U.S. finance + crypto audience. Approved: "automated
  crypto trading (strategies)", "AI-formulated crypto trading strategies", removes emotion, predefined market signals,
  moves to cash in drawdowns, no third-party bots, "the new era of crypto investing". RED: quantitative, AI trading /
  AI strategies / AI-powered / AI product, guaranteed results, make money / get rich, price predictions, advice/timing,
  retire early, IRS compliant, calling iTrustCapital an exchange or trading platform, 401K/IRA claims, diversification
  advice, attacks on competitors/banks/regulators, insurance claims, celebrity likeness, bank logos, unlicensed music,
  over-promising lifestyle imagery, standalone "automatically buy and sell crypto". Hook in 1-3 s; vary hooks/angles per
  clip; must not feel like a traditional ad. The user also asked for a short "bing" sound on the first frame.
- The crypto folder (Canton/Coinbase etc.) with the light-blue + white hook was DROPPED by the user - don't reuse.

## Delivery + defaults (user, Nov 30)
- NO name/brand tag (lower-third "COMPANY / NAME") unless the client requirements explicitly ask for one.
- Deliver clips as ONE batch per podcast/campaign (a single message with all the files, numbered 01_, 02_ ...),
  never one-by-one spread through the chat. Keep each campaign's batch separate.
- Slightly more B-roll and animation than before helps (aim ~5 b-roll moments + 2 emoji pops per 25 s clip),
  but engaging moments matter most.
- Card b-roll must FADE out (a shrinking card leaves a tiny box on the face for 1-2 frames).
- If the source cuts to the LISTENER while the speaker talks, drop that part or cover it with b-roll.
- Keyword "tick" SFX land on the word onset and can mask a soft first consonant ("wife" heard as "life").
  If verify hears a keyword wrong, drop it from `keywords` for that clip.
- Pick moments for SCROLL-STOP value, not just topic: big numbers ($100 trillion, 60M Americans), confessions
  ("none of us want to look dumb"), relatable pain (leaving a kid's birthday party for a crash), us-vs-them
  ("gatekept for the rich"), self-help lines ("who you do business with really does matter").
- Wide two-shots: a split screen puts the far speaker's face under the title. Cut those lines or cover them.

## Swipe-away fix (Dec 1: clip 09 lost 66% in the first seconds)
- FIRST FRAME must be sharp and settled: no blur-in, no zoom-in (both caused a soft or jumping frame 0-7).
  Frame 0 is written as a copy of frame 1.
- Title: 2 short lines (2-4 words each), `hook_max: 150` so it reads in half a second. Curiosity/payoff, not a topic label.
  Bad: "IN CRYPTO YOU'RE ALWAYS TRUSTING SOMEONE". Good: "WHO DO YOU / REALLY TRUST?"
- Cold open on the most concrete, emotional or surprising line, never a definition ("Crypto requires trust").
  Reordering lines is fine if meaning is unchanged (e.g. "I lost all these gains, I had to explain it to my wife").
- Pacing: `pause: 0.25` (cut every silence > 0.25 s, the old default left 0.3-0.6 s gaps).

## Cut words + layout (Dec 1, round 2)
- Whisper still "hears" a chopped word, so verify passes while viewers hear "...'m crypto". Hand EDL edges are now moved
  OUTWARD to the nearest quiet frame automatically (`edl2.fix_edges`, on by default; `lock_edges` pins a hand-checked
  cut). Run `cutcheck.py spec.json out.mp4.edl.json` after every render: it lists cuts where the audio AT the cut is loud.
- If the fixer pulls in a connector at the very start ("And none of us"), lock the start at the dip before the real word.
- Layout: title 50 px higher (HOOK_TOP_Y 205), CAP_GOAL 1220, captions never below CAP_FLOOR 1600, captions dodge the
  SPEAKER's face only (b-roll faces may be covered).
- Camera-switch snapping must also check the AUDIO is quiet (word timings miss decays: it clipped "crypto").
- Read the FULL verify transcript of every clip, not just the match %: stray fragments ("is this", "of", "this thing")
  show up as extra words there. Overlapping/abutting pieces can replay a syllable - merge them.

## What actually worked (user data, Dec 2) - COPY THIS
- NFL clips: ~70% viewed (swipe ~30%), 80-90% average watched. iTrust clips: 66% then 83% SWIPED. The difference:
  1. First words = a raw personal LOSS ("Grandfather just died...", "They said I was too much of a liability").
  2. Title = a PERSON + CONFLICT headline ("GRANDPA DIED. THEN HE GOT KICKED OFF THE TEAM", "SEC STAR QB REJECTED BY
     THE NFL"), white/black, hook emoji. NOT a topic label ("WHY CRYPTO REALLY DROPS" = swipe).
  3. Sad piano (music 22) on emotional stories.
- Ship only the best 2-3 clips of an episode. Explainers (how a strategy works) do not stop the scroll.
- Research (Dec 2): first 0.5 s needs face + motion + 4-5 word text hook; stakes-escalation hooks retain best; give
  dark/flat footage a colour grade (`grade: [1.12, 8, 0.88, 1.18]`); test ONE opening change at a time.

## Zoom/webcam grid podcasts (First Press, Dec 3)
- 3-panel Zoom grid: crop the TALKING person's panel into its own source first (ffmpeg crop ~618x800, inset a few px
  so neighbouring panels don't show), then render from that file.
- Webcam faces are huge: set `min_fit: 0.55` so the shot pulls back and captions sit under the chin, not on the mouth.
- Fast talkers with many "like"s: when the cut list is hand-auditioned word by word, set `fix_edges: false` (the
  fixer can drag removed fillers back in when word timings are loose). Never let two pieces overlap (replays a word).
- Vary the accent colour per clip (anti "AI spam" look): yellow, green, orange, red, teal, pink, blue, white.

## Zoom webcam panels: shrink, never squash (Dec 3, First Press v3)
- A webcam panel (618x800) is already a close-up: at full 1080 width the face fills the screen and the captions land on the chin.
- render.py compose_fit now SHRINKS the panel (keeps its aspect ratio) onto a blurred copy of itself when the pull-back wants more
  than the panel's width. The old code squashed the height instead, which caused the "smushed" jitter.
- With CAP_GOAL 1080 and min_fit 0.55, the captions sit around 60% of the screen height, under the chin, and never on the face.
- Short freezes in Zoom sources are lag in the original recording (check the frame diffs in the source before blaming the edit).
- Cut fixes: when two words are glued together (no silence between "like" and "froze"), end the clip on the word before
  ("it just didn't work.") rather than keep a chopped fragment.

## User feedback Dec 3 (clip 8 redo + new moments)
- NO ZOOMS. No punch-ins on cuts (jump_zoom is ignored now), no re-framing glides. ONE fixed framing for the whole clip
  (layout key = whole clip). A podcast guest barely moves; a head tilt in frame is fine. Hard cuts, no 3-frame blends.
- Everything slightly higher: title HOOK_TOP_Y 180, speaker right under the title, captions TOUCHING the chin (not covering it).
- Cut words: build every EDL with `wordcut.py SRC words.aligned.json '[[first_word_start,last_word_start],...]'`.
  It puts each edge at the quietest 5 ms point between the neighbouring words. Then audition, and listen for:
  a ghost word at the very start (the tail of the previous word: start on a word that follows a real pause instead),
  and "like, like" (the aligner DROPS fillers, so the words list can hide them: check the audition transcript).
- Moments: "wide bar, not a loose bar". Scan the WHOLE episode for anything a stranger would stop for: a surprising
  story with a payoff, a hot take with a number, useful advice people relate to, a big money figure plus a founder's
  fix. The bar for quality stays the same; still drop anything without stakes for a general viewer.

## Leaks found by verify (Dec 3, batch 2)
- The camera-switch snap used to EXTEND pieces up to 0.22s into "silence". The aligner had missed a mumbled "you know", so it leaked in. Pieces are now only ever trimmed, never extended.
- An aligner "I think" at a start was really "like, like". Always audition the first piece and start on a word after a real pause.
- Numbers split into tokens ("$20" + ",000") rendered as "$20". Comma tokens are now merged into the previous word.
- A mumbled "you know" glued onto the next word ("know|some", no gap) is missed by both the aligner and audition-of-the-piece. Only verify.py on the full render catches it. Fix: find the 10 ms energy dip just before the real word and cut there (Willie 1617.23 → 1617.38).

## JITTER root cause (Dec 3, user: "unwatchable")
- Video: every piece got its own face-centred x from the shot analysis (Willie 0.46/0.41/0.54/0.47). Webcam panels are cropped (min_fit), so the picture slid sideways up to ~250 px at every cut. Now one x for the whole clip (duration-weighted median, `lock_x`).
- Captions: re-placed per chunk by the face dodge and grown in 0.94→1. Now one fixed caption height for the whole clip, touching the chin from the locked layout, with no grow-in (`fixed_caps`). The dodge only runs during full-screen b-roll.
- Still to avoid: cutting tiny breaths (<0.4 s). Every cut is a head jump, so only cut real dead air, fillers or stutters, and merge contiguous pieces.

## Campaign briefs (Google Doc) + multi-camera studio (Dec 3, Aspire / IShowSpeed)
- Read the brief first: `curl -sL "https://docs.google.com/document/d/<ID>/export?format=txt"` (use format=html to get the link targets: logo Dropbox, content folder).
- Aspire brief: ONLY footage from the episode. No stock B-roll; use the episode's own inserts (stream crowd footage, PC shots). Aspire logo on every clip (`logo` spec, white version). Music allowed but never louder than the voice. Hooks must be true, with no exaggeration.
- Multi-camera: map every camera switch (frame-diff > 18 on a 96x54 grey frame), thumbnail each shot, and never keep a listener cutaway under the speaker's words. Drop the line or end before it.
- The framing lock is now PER CAMERA (shots grouped by face size and position). One fixed framing per angle, so cuts never slide.
- `jittercheck.py OUT.mp4` tracks the face per frame. DRIFT (the face slides >25px with no picture cut) must be 0 before sending.
- Studio cameras (not webcams): use `fit` 0.6 (one size for every camera, so the box never changes at camera switches), `head_gap` 110 (hair clears the title) and `chin_off` 75 (here the YuNet box ends AT the chin; the webcam value was -30). Always do a 4 s test render with one piece per camera and look at it before the full renders. The renderer prints `layout ...` per camera.

## Rescan lessons (Dec 4, Aspire clips 06-07)
- Read the render log's `camera N: k shots locked` lines. A camera group with **1 shot** whose x/y differs from the
  big group of the SAME camera means the picture re-frames on that piece (jittercheck showed DRIFT 100-158 px at the
  end of the FIFA clip). Drop or swap that piece; don't ship a re-frame.
- verify's verbatim pass catches repeats that the aligned words hide ("That's the, that's the number one rule" showed
  up only in verify). Fix by starting on the energy dip before the SECOND copy (audition each candidate start).
- verify DEAD AIR inside one piece (a 0.6 s pause before "got kicked out"): split the piece at the silence.
- Removing a pause can push a clip under 15 s: add the next adjacent true line, never padding.
- Captions read from the aligned words: fix ASR brand misspellings there ("ISO speed" -> "IShowSpeed.") before rendering.
- Listener cutaway on a key line: cover it with a full-screen b-roll insert from the SAME episode (brief: no stock).
- Skip moments where people talk over each other or that end on a listener shot (the "1M subs in a week" bit).
- B-roll that starts before ~4 s is SILENTLY SKIPPED (hook protection). The school clip shipped Emma under Speed's words
  in v2 because of this; verify can't tell (it sees Emma's face as "speaker visible"). Set `broll_min_t` in the spec
  when a cover must start early, and ALWAYS look at a 1 fps contact sheet for listener faces.
- Full-screen b-roll is now static by default (the old snap-zoom + push broke "no zooms"; `broll_zoom: true` to re-enable).
- verify.py used the DEFAULT source's audio energy for every spec (crashed past that file's length). Fixed: it sets
  `M.SRC = spec["src"]`. If verify prints nothing for a clip, it crashed: rerun and read the traceback.
- A captioned "CAN CAN" in the contact sheet = a repeat the audition merged. Read the caption strip word by word.
- When the speaker's first word starts under the previous shot (listener on screen), cover the whole opening line with
  same-episode footage that matches the words (old stream footage under "I don't stream as much"), with `broll_min_t`.
- Wait loops: never put `exit` inside an `until` condition; use a function that returns 1.

## Inside Deal brief (Dec 6) — "old money"
- Two versions per clip: YouTube logo + Instagram logo (handle pills in the Drive folder; NOT TikTok). Logo spot = same
  as Aspire: centered, `{"width": 520, "cy": 1560}` — not too low, never in a corner.
- Calm palette only: black/white, tan, olive, cream, sand, sage, camel. No bright purple/pink/blue.
- End card: `spec["outro"] = {}` -> outro.py APPENDS ~2 s after the last word (never over the clip): last frame blurs
  + darkens, serif card "LIKE FOR MORE / insights" (EB Garamond, cream + tan) fades in, thin rules draw outward,
  logo re-placed sharp, music continues (renderer writes OUT.meta.json with mstart) and fades. Loop dissolve is off.
  A partial blur band left hard seams — blur the whole frame.
- Drive "Quota exceeded / too many downloads" on gdown: anonymous quota. Retry every 10 min in the background, or
  download through the user's connected Google Drive (Composio GOOGLEDRIVE_DOWNLOAD_FILE).

## Dec 6 — snap + end-card speed (user feedback)
- Opening sound: user asked about a "snap into place" hit, auditioned A–L (snapD etc.), liked none -> DECIDED: keep the original
  ding (`start_bing` "586"). Don't change it again unless the user asks.
- End card ("LIKE FOR MORE insights"): must be gone almost instantly — the user says even ~1 s kills retention. Default `secs` 0.75:
  blur cut in 0.10 s, text up by ~0.14 s, readable ~0.6 s, then the clip ends. Full-frame blur + sharp handle logo is approved.
- Watermark = the correct podcast's handle logo for each platform version, visible for the WHOLE clip including the end card.
- ffmpeg gotcha: `adelay` followed by `apad=whole_dur` + `atrim` silently SHORTENS audio (an audition went silent halfway through).
  Pad first (`asetpts=N/SR/TB,apad=whole_dur=X`), then `adelay`, and join segments with the concat FILTER, never `-c copy`.
  Always decode the finished file and check every segment has its peak before sending.
- `outro: {}` (empty dict) is FALSY in Python — the end card was silently skipped. Renderer now checks `spec.get("outro") is not None`.
  Also fixed a missing `+` in the music filter string that crashed every outro clip. Always look at the last second of a test render.
- Long-chunk align.py (13 min audio) gets OOM-killed. Transcribe long, then align only each candidate window (±5 s).
- Inside Deal ep (Ryan Serhant): single camera holds per speaker. A camera switch mid-quote is not always a listener cutaway — check
  whose mouth is moving: at 2974–2983 the HOST says the "your 20s" line (cold open confirms: editors cut to him for it).
- Old money look: no hook emoji, calm accents (tan, sage, camel, khaki, sand, light olive, cream), music 122/22/587.
- The renderer does NOT remove pauses inside a piece (output length == EDL length). verify caught 0.7–1.1 s dead air in
  3 of 7 Inside Deal clips. ALWAYS run `desilence.py SRC EDL 0.3` after wordcut and render the split EDL.
- Whisper (with a vocab prompt) silently DROPS disfluencies ("I don't, I don't", "was, was", "um", "it's not a, it's not a").
  verify's verbatim pass hears them. To locate them, re-transcribe the window with a disfluent initial_prompt
  ("Umm, so, uh, I- I don't, I don't know, like, you know...") and read 20 ms energy for dips between words.
- When a filler is glued to a key word with no dip (e.g. "a valuation-um"), restructure the clip and re-hook rather than force a cut.
- Inside Deal delivered (Dec 6): 7 clips x (YouTube, Instagram), ranked: 14M house, GTA office bet, good vs great leader, PTO,
  targeting 14-year-olds, advice for your 20s, valuation prison. Final specs in handoff/specs/id*_yt.json (ig = same + IG logo).

## Dec 6 (later) — user feedback on the Inside Deal batch
- #1 (13-year-old / $14M house) was "boring": a famous number alone is not a moment. #2 GTA and #7 valuation were good
  moments "articulated incorrectly": tighten the story to setup -> turn -> payoff, cut side tangents, re-hook to what is SAID.
- Cut-off words: delivered #7 had dangling "and"s at piece ends. ALWAYS run `earcheck.py SRC EDL` on the final (desilenced) EDL:
  it transcribes the concatenated audio with a disfluent prompt and marks cuts `||` and low-confidence words `?x?`.
  Any `?word?`, dangling and/so/you know, or a half word at a `||` must be fixed before rendering.
  A `you know` glued mid-sentence can often be removed by splitting on the 20 ms energy dips (envat.py) around it;
  if a filler is glued to the next word with no dip, start the piece on the word after it (e.g. "There's" not "and there's").
- MUSIC (new rule): the bed stays CONSTANT under the whole clip (no ducking to silence near the end) and continues straight into
  the end card, ~+4 dB louder there. Renderer: `music_const_db` (default -26 LUFS) when `outro` is set; tail written to
  OUT.tailmusic.wav and used by outro.py. Don't re-render delivered clips just for this.

## Dec 7 — round 2 + B-roll experiment
- Round 2 delivered (ranked): GTA rework, make the decision/then make it right, no backup plan, 3 people must vouch, wrong price = prison.
  verify caught a WEAK OPENER ("And I think...") -> start on the claim ("In the age of social media..."), and a half "100%" leaking
  before "Developers" -> end the piece right after "prison" (1203.90). verify can mishear ("so backup plan"): confirm with envat/earcheck.
- B-ROLL EXPERIMENT (user's reference shorts): camera SHUTTER instead of the ding at frame 1 (`start_bing: "shutter"`), mouse CLICK on the
  cut into b-roll, SWOOSH peaking on the cut back + sideways motion smear on the last 0.12 s (`broll_sfx: {"in":"click","out":"swoosh"}`).
  Full-frame b-roll (`style: "full"`), captions/hook/logo stay on top, speaker audio continues. Waiting on user verdict before using it by default.
- SFX are synthesised for free by `sfxgen.py OUTDIR` (shutter.mp3, click.mp3, swoosh.mp3), no downloads.
- Free b-roll sources: Wikimedia Commons via `https://api.wikimedia.org/core/v1/commons/search/page?q=<terms> filetype:video` (the
  commons.wikimedia.org API and upload.wikimedia.org rate-limit this proxy hard: 429 for 45+ min; transcoded 1080p files sometimes still
  work). Internet Archive works reliably (advancedsearch + /download/), filter by licenseurl (publicdomain / CC BY). Skip news/tragedy footage.
  Low-res (480p) b-roll upscaled to 1920 tall looks bad: prefer 1080p+. Pre-crop wide footage to a vertical file so the subject sits mid-frame.
- Used here: NYC drone shot "Aerial views of Midtown Manhattan" (Wikimedia Commons, 1080p transcode, t=336) and "4K Free Stock Footage:
  Early Night Forest Fire (Portugal)" (archive.org, CC BY 3.0, t=9-13) -> credit in the post description if a b-roll version is posted.

## Dec 7 (later) — B-roll becomes standard for Inside Deal + layout raised
- User verdict on the experiment: KEEP THE DING at frame 1 (not the shutter). B-roll on every clip, with a BIG clicky mouse click on the
  cut in (sfxgen click = chunky 1.7 kHz body + snap, in_vol 0.8) and the swoosh on the cut back (liked as is).
- "More jittery" with b-roll. Causes found and fixed: (1) my sideways smear + 80 ms crossfade on the exit gave 2-3 ghost frames -> click/
  swoosh mode now uses HARD cuts both ways; (2) 30 fps footage sampled into a 24 fps render judders -> pre-render every b-roll as a
  vertical 1080x1920 24 fps file (`crop=ih*9/16:ih,scale=1080:1920,fps=24`; 30 fps sources retimed frame-for-frame with setpts=PTS*30/24);
  (3) never put two b-rolls < ~1 s apart: the speaker flashes for a few frames between them. Prefer steady shots (drone/tripod).
- LAYOUT (user: "bring everything up a bit, captions closer to the middle, never on the face"): spec `hook_top` 150 (was 180),
  head_gap 70 (was 110), chin_off 60 (was 75), fit 0.56 (was 0.6). Captions moved up ~100 px (to ~y 1195), still under the chin.
- The aerial "Midtown Manhattan" Commons video has many distinct NYC looks (Times Square t~84, towers t~180/240, golden skyline t~300-348):
  one download covers New York / office / sales / CEO / developers moments.
- REAL b-roll jitter root cause (Dec 7): renderer picked b-roll frames with int((t - t0) * fps); when t0*fps lands within float error
  of an integer, floor() flips -> frames 7,7,9,10,10,12 (a repeat + a skip every few frames). Fixed with +1e-3. ALWAYS check b-roll
  windows by matching output frames to source frames / scanning for exactly-repeated frames (diff < 0.05) before delivery.
- Some SOURCE footage has uneven cadence baked in (edited 30->24 fps, speed ramps): e.g. the Midtown aerial at t~84 and t~300.
  Scan candidates with per-frame diff (coefficient of variation < 0.1 over 3 s, no cut) and use only smooth stretches
  (aerial smooth: 115-129, 181-197, 235-264, 302-311, 322-341 s).
- verify.py's JITTER band is fixed screen rows: after raising the captions, caption word changes inflate it (false alarm).

## RULE (user, Dec 7): captions NEVER cover any part of the face — NOT EVEN THE CHIN
- "Caption touches the chin" is no longer the goal. The caption top must sit fully BELOW the chin in every frame, including when the
  speaker looks down (the chin drops ~30-60 px; the first-frame layout misses it — the GTA render had 393 chin frames).
- Enforced in code: the renderer logs `max_chin_intrusion_px` + `caption_on_face` in OUT.faces.json; `render_clear.py SPEC` (what q.sh
  now runs) re-renders with chin_off raised by the intrusion + 15 px until both are 0 (max 3 renders). Never deliver a clip whose
  faces.json shows caption_on_face > 0. Keep captions as high as that allows (user still wants them toward the middle).
- Delivered Inside Deal round 3 was NOT re-rendered for this (user: just keep it in mind going forward).

## Dec 9 — new start sound + swipe-in intro (user-picked), Gurudev / Art of Living campaign
- START SOUND: the bell "isn't working". User picked Freesound #372899 "Quick Swhooshing Noise" (FairhavenCollection, CC0,
  `assets/sfx/qswoosh.mp3`) from an audition of 10. Spec: `"start_bing": "qswoosh", "start_bing_vol": 0.55` (peak ~30 ms in).
  NEVER synthesise SFX (user: generated ones "don't come out well"); find real free ones and AUDITION them first.
- How the match was found (first audition was rejected as "nothing similar"): isolate the reference sound where NO speech
  overlaps it (scroll gaps in the user's screen recording = digital silence; the start of a short is cleanest), then
  rank a big pool with `sfxmatch2.py REF.wav "onset" DIR maxlen` (onset-aligned log-band spectrogram distance).
  Pool: Freesound search HTML works without login:
  `https://freesound.org/search/?q=whoosh&f=license:"Creative Commons 0" duration:[0 TO 0.8]&page=N` -> grep
  `data-mp3="...-lq.mp3"` and swap to `-hq.mp3`; plus Mixkit sfx previews. Audition video = REFERENCE first, then each
  candidate twice, labelled; check every segment has audio before sending.
- SWIPE-IN INTRO (user: "the speaker swipes into frame with motion blur… black, then the person comes in… 0.5–1 s max,
  and they must already be speaking"): spec `"intro": {"dur": 0.26, "from": "right"}`. Speaker layer slides in over black
  (ease-out cubic) with horizontal blur ~ speed; hook + captions stay put; voice runs from frame 0. Settled by ~0.17 s.
- `"freeze_open": secs` holds the first speaker frame under the first word when the source cuts to the speaker a beat late.
- SIDE ANIMATIONS = emoji pops (`emoji_pops`), 2 per clip on key words, never during b-roll. Calm Noto emoji set added
  (pray, sparkles, brain, heart, salt, hourglass, guitar, seedling, sun, …) from
  `cdn.jsdelivr.net/gh/googlefonts/noto-emoji@v2.047/png/512/emoji_u<code>.png`.
- B-ROLL is standard again (user: "we've been slacking"): 2–3 per clip, click in / swoosh out, hard cuts. Use it FIRST to
  cover listener/wide cutaways, then on concrete words (pinch of salt -> pepper over food, guitar string -> guitar).
  Mixkit stock video works: `https://mixkit.co/free-stock-video/<tag>/` (browser UA) -> `assets.mixkit.co/videos/ID/ID-1080.mp4`.
  Pre-render vertical at the SOURCE fps (29.97 sources need their own 29.97 b-roll files, else judder).
- SHOT MAP: `shotmap.py SRC OUT.npy` (YuNet, 4 fps): 2 = speaker close-up (white robe below a big face), 1 = other person,
  3 = wide, 0 = none. Map every EDL into output time and cover every non-speaker run with b-roll or cut it.
- Shell gotcha: ffmpeg inside a `while read … <<L` loop eats the list -> always `ffmpeg -nostdin` / `< /dev/null`.
  And `pgrep -f "x"` inside `bash -c '...x...'` matches itself.
- Gurudev brief (ClipFarm): Gurudev on screen >= 50 %, one idea, 15–45 s, calm/wisdom-first, no ads (ep3 has Athena + AG1
  reads ~12–17 min and ~23 min), no health/cure claims, b-roll <= 1 per 7 s and never most of the clip. Post text must name him
  (Gurudev / Sri Sri / Gurudev Sri Sri Ravi Shankar), tag @Gurudev, and carry #artofliving #Gurudev #SriSri + host tag.

### Dec 10 — pitfalls found during the Gurudev batch
- **broll_min_t trap:** a B-roll whose output start is < broll_min_t (default 4.0 s) is silently skipped. If that B-roll was covering a host cutaway, the host shows. Renderer now prints `WARNING b-roll SKIPPED`; always grep logs for SKIPPED and set `broll_min_t` (e.g. 3.4) when a cover B-roll starts early.
- **False chin flags at B-roll edges:** face detection on the frames right at a B-roll cut gave bogus "caption on chin" hits, which pushed chin_off to 190–340. Frames within 0.2 s of a B-roll edge are now ignored by the caption/face checks.
- **Beards:** detector chin is above the real beard bottom; for long beards render_clear legitimately raises chin_off to ~150–175. That's expected, not a bug.
- **Stock crops:** check the 9:16 crop of every stock clip (a "lotus" crop landed on a duck). Look at a frame before using.

### Dec 10 (later) — user: "still a bit jittery" + "never start on black"
- **Never a black first frame.** New intro spec (now the default for every clip):
  `"intro": {"dur":0.2,"from":"right","start":0.5,"bg":"blur","rgb":14,"flash":0.35,"blur_max":61}`
  Frame 0 = blurred, darkened copy of the shot with the speaker ALREADY HALFWAY IN; he snaps to centre in 0.2 s
  (cubic ease-out, motion blur capped so frame 0 is still recognisable, RGB split while moving), then a 0.13 s
  white landing flash. Voice + quick swoosh from frame 0.
- **Jitter = too many jump cuts.** desilence at 0.3 s left a head-jump every 1-2 s. Rule: merge every gap <= 0.5 s
  (keep the short pause), EXCEPT cuts that remove a filler/restart. Find those by ear-checking each short junction on
  its own (`earcheck.py SRC '[[a_end-1.2, b_start+1.2]]'`) - "like", "uh", "when you're, that" restarts must stay cut.
  Typical result: 12 pieces -> 5-7.
- verify.py "dead air" right before the end card can be the ASR missing words under the music swell: ear-check the
  output tail before believing it.
- Glitch frame right after a b-roll exit (renderer composes one bad frame on the first frame of the next piece): set
  `"pad_out": 0.17` on that b-roll so it holds ~4 frames past the cut. verify's FLASH FRAMES line catches it.

### Dec 10 (3) — b-roll transition jitter + end card text
- END CARD TEXT IS ALWAYS `"outro": {"text": ["LIKE FOR MORE", "insights"]}` (user, Dec 11 — final). Not "FOLLOW FOR MORE", not "wisdom".
- B-roll transition jitter root cause: a b-roll edge a few frames away from a jump cut gives TWO picture changes in a row
  (b-roll -> 1-6 frame sliver of the old piece -> head jump). Renderer now snaps edges onto nearby cuts
  (exit: cut within -0.3/+0.8 s; entry: cut within -0.8/+0.3 s; `broll_snap: false` disables) and logs
  `b-roll exit/entry snapped`. Bonus: the b-roll then hides the jump cut. When placing b-roll, prefer windows that
  START or END on a cut.
- When measuring jitter with frame diffs, caption word changes cause 4-8 point spikes: crop to the picture above the
  caption band before judging b-roll cadence.
- Snapped edges overlap the cut by ONE frame (entry starts 1 frame before, exit ends 1 frame after): frame rounding
  otherwise left a 1-frame sliver (seen on 2 of 10 clips).
- Caption JUMP at b-roll: a b-roll covering a wide/host shot used THAT shot's layout for the caption height (~300 px
  higher). Captions during full b-roll now keep the speaker's caption height (`_spk_cap_y`).
- B-roll that covers a cutaway: check the cutaway's real start; the source may switch a few frames before your word
  time (3-frame host split screen on the climber shot). Start the b-roll 0.25 s earlier.
- Avoid busy footage (crowds, fast pans: frame diff ~40/frame); it reads as jitter. Prefer slow, steady shots.
- GATE before sending: `python3 -I edgecheck.py OUT.mp4 ...` -> every b-roll edge exactly one picture switch.

### Dec 11 — 60% of viewers scrolled away: OPEN ON THE BIGGEST LINE (user)
- The moment itself is what holds people; sfx/visuals/hook can't save a weak first sentence.
- Every clip opens on its single biggest line: a bold claim, a striking metaphor, or a troubling truth. No "I would say",
  no "And", no definitions-before-the-point, no context that only makes sense after the question ("Immaturity. One word.").
- It's fine to REORDER pieces (cold open) as long as the meaning is unchanged: move the payoff line to the front
  ("Intuition is a very shy guy..."), or end on the mic-drop line. Never duplicate a line.
- The opener must be ON THE SPEAKER'S CAMERA. Check every piece against the shot map (gsm*.npy, cls 2 = speaker
  close-up) before rendering. A b-roll can't cover the first ~3.5 s (the intro and hook need the face).
- Tighten to ~15-25 s: drop side detours ("Is it any different for women?").
- After reordering, recheck every b-roll and emoji source time: each b-roll must sit inside ONE piece (edges on the
  piece edges are ideal, since they snap to the cut); drop any that land in the first 3.5 s.
- Check the LAST second too: a camera switch to a host split-screen in the final 0.4 s put the hook over the host's
  face (verify: "title on face"). End the clip before the switch (end on the line before it).
- verify word-match % is low after a reorder (it compares to source order): not an error.

## Dec 11: captions too low on a bearded speaker

- render_clear's face check false-flags Gurudev's beard and hand movements (5–12 frames, "intrusion" 12–138 px),
  then pushes chin_off to 300+. It also WRITES that value back to the spec, so later re-renders inherit it.
  The result was captions on his chest (~y 1350) instead of just under the beard (~y 1200). The user caught it.
- Fix: set chin_off by eye (140–155 for Gurudev at fit 0.56 / head_gap 70: caption top lands right under the beard),
  and set `"chin_lock": true` in the spec so render_clear keeps it. Then CHECK BY EYE with a 1 fps contact sheet
  (`ffmpeg -vf fps=1,scale=270:-1,tile=9x2`). The caption must touch neither beard nor chin in any frame.
- Rule of thumb: if render_clear raises chin_off more than once, the detector is wrong. Look at the flagged
  timestamps before accepting the new value.
- Stock with natural flicker (lightning): measure per-frame brightness and use only a smooth stretch; a strike→black→strike
  at the B-roll entry reads as a glitch (edgecheck flags it). Shorten the B-roll to the smooth window if needed.
- A B-roll can span several pieces when they're in source order. Cuts that remove long pauses hide under it (no jump cut).
- Check every piece for internal pauses >0.6 s from the word times, not just the junctions (voice clip had three 1.2 s pauses).

## Dec 12: retention research pass (user posted 2 recut clips: 60% and 65% swiped away)

Benchmarks: on YouTube "viewed vs swiped away", under 60% viewed rarely performs; good is 70-80%+ (Galloway/Gileta
3.3B-view study via QuickReel; FalconVid). Our 35-40% viewed is far below. Most swipes happen in the first 1-2 s.
What we changed, and why:
1. HOOK TEXT MUST OPEN A LOOP, NOT GIVE THE ANSWER. Old hooks stated the payoff ("STRESS SHOULD BE A PINCH OF SALT")
   and then he said the same line, so the viewer had everything in 1 s. Now: a specific question / promise the clip
   answers within ~3-6 s ("HOW MUCH STRESS IS TOO MUCH?"), 3-7 words. @Gurudev's own channel (vidIQ, last 30 Shorts):
   question / "how to" titles median ~46k views vs ~33k overall; vague announcement titles are the bottom.
2. FRAME 0 MUST BE SHARP. The blurred swipe-in intro made frames 0-3 an unreadable smear. Dropped the intro and the
   start swoosh (no SFX over the first word). Frame 0 = the speaker, sharp, already talking.
3. FACE BIG. fit 0.56 put his face at ~17% of screen height inside a band with a dark strip below. Now fit 0.8 +
   head_gap 40 (~2x face area). Caption must stay above the bottom 20% (app UI). chin_off per camera at fit 0.8:
   ep1 Mayim 170, ep2 Asprey 50, ep3 Finding Mastery 210 (checked by eye, chin_lock on).
4. PACE: spec "speed": 1.1 (make3 built-in; pitch kept, every frame kept, end card stays 1.0x). Calm speakers.
   edgecheck needs --speed=1.1 (b-roll windows are pre-speed times).
5. Never run more than 2 renders at once: 6 parallel make3 deadlocked the 4-core box (load 24, no progress for 20 min).
- FINAL fit-0.8 values (Dec 12, checked by eye on every clip): head_gap ep1 105 / ep2 95 / ep3 85 (his hair sits
  ~100 px above the detector's face box: smaller gaps put hair under the hook). chin_off ep1 170, ep3 210
  (stick shot 140), ep2 125 (bored 85). Each shot differs: always look at a 1 fps sheet before delivering.
- Check every piece for internal pauses > 0.5 s from word times, before rendering (found 3 more this pass).
- q.sh BUG: it counted `pgrep -f "code/make3.py"`, which also matched my own wait loops (their command line contains
  that text), so the queue silently stopped starting renders. Now counts `python3 [^ ]*make3[.]py`. Never put the
  literal "make3.py" in a wait loop.

## Dec 12 (2): user - speaker UP until his hair almost touches the hook, captions closer to the middle
- hook_top 115 (was 150), hook_max 128 (was 150): hook bottom ~530 instead of 550-620. Frees ~100 px.
- head_gap so the HAIR (not the face box) nearly touches the hook: ep1 65, ep2 70 (bored) / 50 (other shot),
  ep3 40 (stick 60, auth 65). chin_off: ep1 120, ep2 85 (bored) / 125, ep3 140 (stick 80, auth 190).
- Captions now sit ~y 1150-1320 of 1920 (was ~1400), still just under the beard. 1 fps sheet check on every clip.

## Dec 14 — MyPip / Dragons' Den brief (ClipUp, paid per view) — `brief_render.py`
- Reading a brief Google Doc: the Composio Drive connection gets 403 on docs the user didn't open through it. The public export works: `curl -sL ".../document/d/<ID>/export?format=html"`, then pull the hrefs (they're wrapped in google.com/url?q=). Public Drive folder listing: `https://drive.google.com/embeddedfolderview?id=<FOLDER_ID>`, then `python3 -m gdown <FILE_ID>`. Example videos may be private ("can't download"); the brief text was enough.
- TV-show footage (multi-camera edit, wide shots, screen shots) + a brief that asks for the Instagram "boxed" layout → `brief_render.py SPEC`: black 1080x1920, the 16:9 video full width in the middle (y 656–1264), hook above in white with *yellow* key words (auto-fit to 960 px, max 84–96, break long hooks into 3–4 short lines so the text stays big), word-by-word captions under the video (Montserrat Black 88, active word yellow). Hook + captions stay up the whole clip, so: NO end card (it would break "captions on the whole clip"), NO stock B-roll (official footage only), NO added music (the show's own score already plays in the pauses at about −32 dB; a second bed clashes). Speed 1.1 is still on.
- Captions are made by transcribing the CUT audio (large-v3-turbo), so their times are already on the output timeline. Then: name fixes (Michelle→Michele, MyPIP→MyPip, iPod→iPad), split tokens merged ($100 + ,000), and `phrase_fixes` in the spec for words heard wrong. Check every caption line against the source transcript; "Captions badly out of sync / wrong" gets a clip rejected.
- MMS align of a 10-minute file OOM-killed the box. Align in 60 s chunks (`alignchunks`). Overlapping TV voices fool the aligner (it put "beta users" 2 s late). Re-transcribe suspicious spots with `transcribe.py range`.
- FLASH FRAMES with TV edits: map the source shot changes once (`select=gt(scene,0.3)` on a 320-wide copy → shots.txt). The renderer holds the main shot's frame when a shot change falls within 0.35 s of a piece edge (audio untouched). Scan outputs with the crop of the video box only (the black frame hides scene changes): `crop=1080:608:0:656,select=gt(scene,0.3)`. No shot may be < 0.2 s.
- Fillers inside TV dialogue: find the "uh" on a 50 ms energy print, then earcheck two cut options.
- Brief hooks were used verbatim (the brief says they already work); one clip per hook, ranked with the brief's "START HERE" hook first.

## Dec 14 (round 2) — user feedback on MyPip: "you're cutting words", "use OUR style", shorter hooks, smaller captions
- CUT WORDS AGAIN. Causes: aligner times are wrong in crosstalk / TV dialogue (it squeezed "Thank you" into 40 ms, put "beta users" 2 s late, and missed whole phrases), so edges set from it landed inside words. NEW GATE, mandatory for every clip:
  1. `edges.py snap EDL.json` snaps each edge to the quietest 20 ms in the gap between words and FLAGS gaps < 60 ms.
  2. `edges.py check EDL.json` re-transcribes every join on its own (1.4 s each side) plus the first and last second. A `?word?` or a fragment next to `||` = suspect.
  3. For a suspect edge, print the energy (`en.py a b`, 30 ms steps) and transcribe 2–3 candidate edges with `edge_candidates.py '[[a,b],..]'`. Pick the one that reads the full words.
  4. After rendering, run `finalear.py OUT.mp4` (filler-sensitive prompt) on the finished file.
  A word end like the "p" of "MyPip" or the "t" of "out" is a small blob AFTER the energy dip. Don't cut at the first dip.
  Whisper on a 1.4 s snippet sometimes puts `||` one word early ("Thank || you"). Confirm with a standalone read before moving an edge.
- When rebuilding an EDL, keep the old pause cuts (I lost the "$25,000 … [1 s + Yeah] … but" cut and had to redo it).
- `brief_render2.py` = our style inside a brief's boxed layout:
  - Source cropped to 4:3 around the speaker, ONE fixed crop per shot (YuNet on 3 frames per shot), placed in a 1080x810 box at y 600.
  - Our Anton hook: 2 short lines, white box + yellow box, -2° tilt, bottom-anchored to the box.
  - Our Montserrat Black word-box captions at 110 px (~70% of our usual 158), 2 words / 12 chars, active word in a yellow box, keywords yellow.
  - Emoji pops: one per clip, on the big number or punchline.
  - B-roll ONLY from the official footage (the brief rejects outside footage), with click in / swoosh out.
  - Crop switch timing: look up the shot at `t + 0.5/FPS`, or the crop changes a frame late (a 1-frame flash).
  - Flash scan crop for this layout: `crop=1080:810:0:600`.
- Hooks: 2 lines of about 13–19 characters (user: "a tad shorter"), facts unchanged from the brief. Open every clip on its biggest line or number. The Dragon's "on a single prompt you could build a video game" went FIRST (the brief order was allowed to change where it doesn't change meaning).
- Caption phrase fixes can now change the word count; the new words are spread over the old words' time span (used to put back a missing "You got this").
- Private Drive example videos: the thumbnail still loads (`https://drive.google.com/thumbnail?id=<ID>&sz=w1000`), which is enough to see their layout.

## Dec 14 (round 3) — "bring the captions up towards the middle" (AGAIN)
- In the boxed layout the captions were under the video box (y 1505). Wrong. Now they sit INSIDE the lower part of the box at y 1190 (just under the chin, near the middle of the screen), one fixed height per shot. A shot whose real chin is lower (a close-up) drops them to chin + 95 (max 1505), so they never cover a face.
- YuNet false faces (hands, iPads, wide-shot reflections) score 0.72–0.83; real faces score 0.90+. Use a threshold of 0.88 and ignore faces < 40 px tall (at 960x540) when placing captions. Check the per-shot caption y list (`_work/shots.json`) and a 1-frame-per-2-s sheet before sending.

## Dec 14 — MyPip round 4 (the user had to remind me of the standard rules — never again)

**Brief layouts get ALL the standard rules too.** "Follow the brief" only replaces a rule when the brief says so. Everything else is still mandatory:
- Bell `586` on frame 0 (vol 0.45).
- A constant music bed at about -27 LUFS under the whole clip, +4 dB on the end card, then a fade-out.
- The "LIKE FOR MORE / insights" end card (0.75 s). In the brief layout, only the area under the hook blurs; the hook stays sharp because the brief says the hook must be on screen the whole time.
- B-roll with its click in and swoosh out. For pitch campaigns, use **official pitch footage only**: product screens, the game on the big screen, the show logo. Not too much: 1 per clip.
- 2 emoji pops, never during B-roll.
- A different accent colour per clip for the caption box and keywords. Hook line 2 stays yellow if the brief says so.
- `brief_render2.py` now does all of these from the spec: `accent`, `music`, `broll_src` [[src_t0, src_t1, broll_src_t(, x)]], `emoji_src` [[src_t, name]]. It asserts no B-roll in the first 3.5 s and no emoji overlapping B-roll. B-roll and emojis are given in SOURCE seconds, so cut changes never misplace them.

**Cut words: the cause and the fix.**
- Aligner word ends come early because the final consonant is missed, so edges placed at aligner ends clip tails ("like", "defensibility").
- Use `edges_silence.py`: walk from the word end to the first ≥70 ms quiet run (floor + 7 dB) and put the edge there. Then eyeball `edge_strip.py`.
- If two speakers' words are **glued** (no silence between "out" and "Thank you", or "Uh, yes"), don't cut there. Change which lines you use instead.
- Every finished clip still goes through `finalear.py` and the flash scan.

**"Articulated incorrectly"** means re-tell the story as setup → turn → payoff, using only the lines that carry it. The POV clip became: dragon's praise → offer → "we'd love to make a deal" → congratulations → what it means to them.

**Frame sheet**: `frame_sheet.sh OUT.mp4 sheet.jpg t1 t2 …` for the visual QA (hook, captions under the chin, emojis, B-roll, end card).
- **QA found (round 4) and now fixed in code/specs:**
  - The shot-change hold window was 0.35 s, and edges 0.35 s from a change slipped through as 0.3 s flashes. It is now 0.5 s.
  - When a B-roll ends 0.15 s before a piece join, the result is a flash. **End or start B-roll exactly on the cut.**
  - The scene detector can miss soft cuts, so always run the scan on the FINISHED clip (crop the box, scene>0.2) and treat any shot under 0.4 s as a bug.
- **Listener cutaway at frame 0** (the show cut to dragons while the founder talks): cover it with `cover_src` (official footage of the speakers, e.g. the wide stage shot from behind the dragons, no sfx, allowed from frame 0). Use this when no silent edge allows a later start.
- **Caption whisper is not the truth.** It dropped "That's cool." and duplicated "Thank you" and "They all need to die". Compare `finalear.py` of the finished clip against the WORDS line and fix with `phrase_fixes` (they now chain). **Never "fix" words into something different from the audio.**
- **B-roll source frames must be checked on a contact sheet.** 80.5 s was the founders, not the product. The real product screens are 99.8 s (Synth Racer) and 119.2 s (Dragon Soul Drift).

## Raw Law Media / Tony Buzbee campaign (brief-specific; Dec 14) + general lessons
Brief-only rules (this campaign only): 4 frames allowed -> 720p source => 1:1 ROUNDED square (frame 04), title above in
the SAME clean font as captions (4-8 words, no clickbait, must match what's said); logo + handle on screen the WHOLE clip
(left, >=90 px from left, >=300 px from top, ~0.7 opacity, uniform scale, never recoloured): one file per platform
(`_ig` @rawlawmedia, `_yt` @raymakesmedia); host on screen >=5 s (real footage; never name the host); name Tony on screen
once (name tag); no emoji/stickers; music under speech; Mixkit only for added media; captions need #ad + platform toggle.
Renderer: `brief3.py SPEC` (examples/rawlaw/*.json). Helpers: `tight.py` (snap ranges to silence), `pieces.py`
(per-piece transcription, `--times`), `en2.py`/`dips.py` (30 ms energy to find word gaps), `ot.py` (source->output s),
`flash.sh` (flash scan), `runq.sh` (2 renders at a time).

General lessons (apply everywhere):
- FRAME DRIFT: pieces must be quantised to whole source frames (and the audio trimmed/padded to the same length);
  every output timing (b-roll, crops, name tag) must use the quantised lengths. Otherwise joins drift a few frames per
  piece and the crop switches before the picture does -> 3-frame wrong-crop flashes all over the clip.
- Snap detected cuts to piece joins (detector lags 2-4 frames at a join).
- Wide two-shots where host+guest can't fit a square: "fit mode" (whole 16:9 frame across the square over a blurred fill)
  = the brief's shared shot; counts as host time.
- Name tag never over b-roll; b-rolls >= 1 s apart (asserted); stock b-roll via `broll_files` (aspect-safe crop).
- Caption whisper ADDS words ("between $10 million and $15 million" when he said "10 and 15"): read the WORDS line
  of every render against the final ear and phrase_fix it. A tile filter's -frames:v counts tiles, not input frames.
- pieces.py merge bug: only merge real overlaps (cold-open pieces are out of order on purpose).
- A full disk leaves 0-byte downloads that look "present": validate every asset with ffprobe.
- Host stutters count too ("you, you still own it?"): if it can't be cut clean, drop the exchange.

### Dec 16 — Raw Law round 3 (admin feedback) — Raw Law ONLY
- Admins: "smaller captions" -> `cap_size` 78 (was 100, ~22% smaller); music "a bit quieter, don't remove it" ->
  `music_lufs` -31 (was -27, ~4 dB down). Both are now brief3.py defaults (brief3 is Raw Law only; make3/default untouched).
- Re-render of delivered clips without moving any caption: copy the spec, set `retx: false` and copy
  `out_clean/NAME_work/words.json` into the new work dir (same EDL + speed = same timing).
- EDGES FROM FORCED ALIGNMENT: full.json word times run ~0.2-0.3 s early, so pieces built from them clip words.
  Align each region (`align.py SRC words.json OUT.al.json`), take start = word.s - 0.04, end = word.e + 0.06, never into
  a neighbour, cut every stutter/restart as its own gap ("very abusive and- and mentally" -> two pieces), then audition
  with pieces.py. energy-only snapping (efix/tight) fails in continuous speech.
- `rl_wides.py NAME|edl.json`: lists the wides (cams.json face size < 0.15) a clip crosses, in output seconds, and
  prints the ready `force_x` list + host seconds. Plan host time BEFORE rendering: a story that lives in close-ups
  (dad clip: 3.4 s) needs an extra line taken from a wide ("and I've been there a year, getting ready to get a big bonus").
- The show's own lower-thirds on some shots ("THE FIRST OFFICE...") are fine when they match what's said.
- Captions censor swears (SWEAR map); the audio is left as said.
- brief3 HOLD RULE: a source camera cut within 0.5 s of a piece edge is moved to the edge (frames cloned), so a
  force_x key must be the HELD shot start, not the raw cut. rl_wides.py models this. brief3 now also adds the exact
  source cuts (shots.txt) that sit >= 0.5 s inside a piece (the scene detector can miss them).
- The show burns its own lower-thirds into some close-ups; a square crop slices them in half ("g his / rm").
  Check a 1 fps sheet; cover with B-roll or show that shot whole (force_x -1) so the graphic reads complete.
- No B-roll in the first 3 s (asserted). B-roll starts must equal a piece start EXACTLY (349.86 vs 349.84 = 1-frame flash).
- "Like," / "you know" glued to a piece start: trim to the next word's aligned start and re-audition.

### Dec 16 (night) — Dulude "jump / in-between when changing frames" (teeth, ghost, unique)
Three different 1-frame glitches at cuts, all from the renderer (the source edit was clean at every join):
1. JUMP-ZOOM FLICKER: the 6% punch-in on same-camera jump cuts was keyed on the SHOT INDEX. In a piece's first
   frames the index flickered between two shots of the same camera -> zoom on for ONE frame, then off.
   Fix (render.py): decide the zoom once per piece, keyed on the CAMERA group; inside a piece only a lasting
   (>= 0.25 s) camera switch resets it.
2. LATE CROP SWITCH: analyze() shot boundaries can sit a frame after the real camera switch, so the first frame
   of a wide got the close-up's crop (a slice of table). Fix: crops change on the frame that VISIBLY cuts
   (64x36 thumb diff > 14 takes the shot just after it); a plan change with no visible cut holds the old framing
   (max 0.2 s).
3. STRAY SOURCE FRAMES (dedupe.py): a run of <= 2 frames with a hard cut on both sides is held over.
QA for every render: `clipkit/cutframes.py CLIP.mp4 sheet.png` = every cut as 2 frames before / 3 after (exact
frames via select, never -ss seeking: seeking showed a fake glitch frame). Adjacent cut pairs (265,266) = an
in-between frame. `clipkit/glitch.py` = isolated stray frames.
LOVE EPISODE: single-person cameras; check who is on screen per piece by eye (tile 2 frames per piece) - a red-
jacket colour detector was wrong. Host on screen while Guillaume talks = cover with B-roll. Clips that are mostly
the host talking (the "negging" exchange) are not Guillaume clips: dropped. make3 does not censor captions: use
spec "fixes" [[s_ws, "B*TCH"]].

## STANDING RULES from the user (Dec 15) — apply to every campaign
- LENGTH: 15-40 s by default (40 s is the hard ceiling, only go near it if the moment needs it). A brief's MINIMUM
  wins if it is higher (Raw Law says 20 s -> 20-40 s). A brief's maximum never stretches us past 40 s.
- NO CUT-OFF SENTENCE ENDINGS at ANY jump cut (the end of every phrase the speaker says, not just the clip's last line).
  Run `extend.py SRC edl.json` on every EDL before rendering: it extends each piece end to where the word really
  stops (energy), capped at +0.15 s and never into the next word (re-transcribes to prove it). Then re-point any
  b-roll anchors that sat on old piece ends to the new ends (else 2-frame flashes).
- BELL on frame 0 a bit louder: start_bing_vol 0.6 (was 0.45).
- HOST TIME: YuNet often misses the far-left host in a wide, so the wide gets cropped to Tony and the host vanishes.
  brief3 now prints HOST-CHECK; if under 5 s, map the source wides (cams.json) to output times with ot.py and
  force_x them to -1 (force_x now matches the nearest shot start within 0.2 s).
- After moving piece ends, every b-roll START anchor must equal its piece start too (454.9 vs 454.81 = 3-frame flash).

## Dec 15 — Guillaume Dulude campaign (default make3 style) — lessons
- MULTI-ANGLE PODCAST, one guest, 3 camera angles: make3 chained them all into ONE lock (single-linkage, dx<0.16) and the
  face was cut off at the frame edge on one angle. Spec `"lock_dx": 0.05` (and optional `lock_dfh`) gives each angle
  its own fixed framing (still no jitter inside an angle). Test-render 4 s per angle first, as always.
- This set's numbers (fit 0.8): head_gap 60, chin_off -60 (chin_off 120 put the captions on his chest), chin_lock.
- LONG LISTENER SHOTS: this show sits on the host's camera for 25-60 s while the guest talks. Map the cuts first
  (`cuts.sh SRC START END`, then ONE frame per shot - don't guess who is on screen from a single sample; I mislabelled a
  36 s host shot as guest). Build the clip so host shots are either cut or covered by B-roll that starts and ends on a
  piece edge or on the source camera cut. Moments that live entirely under a host shot are skipped.
- STRAY SYLLABLES AT EDGES: extend.py only checks that the word ENDS; it doesn't notice a piece end that already
  contains the first 150 ms of the NEXT word ("energy. I" - whisper merges it and the audition reads clean).
  Run `heads.py SRC EDL.json` on every EDL: it flags loud ends/starts; print `en2.py` there and move the edge into the dip.
- `tight.py ... --keep` keeps hand-checked edges and only splits internal pauses.
- `mkspec.py` + `clips.json`: one table per campaign -> make3 specs with every standing default (bell 0.6, hook, b-roll
  click/swoosh, 2 emoji pops, end card, speed 1.1, music bed).
- SPLIT SCREENS + similar sets: this show cuts between guest, host and a side-by-side split, all on the same blue
  background, so scene>0.3 MISSED most cuts. `cuts.sh` now uses scene>0.1. Always look at a 1 fps strip of the source
  range too. For split shots use `"hook_focus": "right"` (or "left" = the guest's side): with the hook up the whole
  clip, make3 then shows only the guest's half as one big face (no host panel).

### Dec 15 (later) — more lessons
- `split_cap_y` (render.py): with `hook_focus`, guest-only crops of split/two-shot frames now put captions at a fixed height under the chin (default = speaker cap y or 1330), never above the face.
- Set `broll_snap: false` when EDL edges are already piece edges; snapping moved B-roll early and covered speech.
- extend.py can pull in fillers or the next word ("so", "you are", "you know"). Always re-audition after it and revert bad extensions.
- `gaps.py SRC A B` lists quiet runs (>=60 ms). If there's no gap between two words, take the edge from the aligned word start and confirm it by audition.
- Video 2 (wide two-shot + close camera): start with chin_off +60 and check by eye on the close camera.
- `focus_cap` (render.py, default 0.62): tightens the guest-only crop of a wide two-shot under `hook_focus`. 0.3 gave a face about as big as the close camera (video 2).
- Fixed a one-frame BLACK flash at wide->close piece edges: the decoded frame was already the next camera while the two-shot crop was applied. The renderer now holds the last good guest crop when the crop finds no face. Check: scan for any frame <60% as bright as both neighbours (center crop).
- finalear on the FINAL mix catches clipped last words that raw audition hides ("bring the [wire]", "your own [stuff]", "aware of [that]"): an aligned word starting 0.0–0.1 s before a piece end means the word is cut. Extend the piece into the next quiet gap.
- A guest line said over a host shot at the very end of a clip (defa "fan") is a cutaway under speech: re-cut it or drop the clip.
- Fix misheard caption words in the aligned json (e.g. "unsuccessful"->"successful", "caught"->"cut") and delete filler words ("uh") that sit at piece starts.

### Dec 15 — YouTube Shorts "smooshed start" (Raw Law, MyPip)
- The user saw the first seconds of audio smoosh on YT upload. Every file already started on an I-frame and nothing used `-c copy`, and good/bad files had the same container layout, so no root cause was proven. Applied the requested clean-start encode anyway.
- Final encodes (outro.py and render.py speed step) now add `-ar 48000 -avoid_negative_ts make_zero` (+faststart was already there).
- For re-wrapping finished clips use `-bf 0` together with make_zero. With B-frames, make_zero delays the whole clip by ~75 ms; with -bf 0 the shift is only the AAC priming (21 ms) on both streams, and A/V sync is unchanged (<1 ms).
- Verify a re-wrap: same frame count, audio match ~0.999 at a 1024-sample lag, first frame I.
- NEVER let a technical pass slow the intro: same first frame, bell on frame 0, same cuts and speed.

### Dec 15 — ROOT CAUSE of the "smooshed first ~2.5 s" (Raw Law + MyPip)
- It was NOT keyframes, VFR or the source. The old brief3/MyPip mux broke the AUDIO FRAME TIMESTAMPS: frames 5..122
  (0.09 s -> ~2.5 s, the length of the start bell) were stamped 1 sample apart (4096, 4097, 4098...) instead of
  1024 apart. Players that follow timestamps (YouTube) cram that audio together. Gurudev/make3 clips never had it.
- Fix (brief3.py): -ss BEFORE -i per piece; voice loudness measured first, then ONE constant gain (linear loudnorm,
  no dynamic ramp); no aresample filters (aformat only); the mix is written to a plain WAV; ONE final encode
  `-c:v libx264 -crf 18 -preset fast -pix_fmt yuv420p -c:a aac -b:a 192k -ar 48000 -movflags +faststart`; no -c copy.
- QA GATE for every delivery, all pipelines: audio frame pts must step by exactly nb_samples:
  `ffprobe -select_streams a -show_entries frame=pts,nb_samples` -> 0 bad steps, and `ffmpeg -v warning -i X -f null -` silent.
  Packet-level dts checks MISSED this; check frame pts.
- Re-renders that keep the moments: reuse the old work/words.json (same EDL + speed = same caption timing).

## Dec 15 (night) — Dulude 1080p batch
- 1080p masters re-downloaded: same timing as the 720p files (0 ms offset checked at 3 points) -> old EDLs + aligned words reuse 1:1.
- With `focus_cap` 0.3 the guest's face is bigger, and the default emoji spot (right of centre, above captions) lands ON the face/hair.
  New spec key `emoji_dy`: 820 puts the pop under the captions (on the chest/mic). Use it on every tight-crop clip.
- B-roll must start/end exactly on a piece boundary when it sits next to one: 0.05 s of speaker before the insert
  (or 0.05 s after it, before a camera cut) is a 1-2 frame flash. Read flash.sh hits as frame strips; emoji wiggle
  and caption swaps also trip it (not bugs).
- Host interjection ("sure, yeah") can hide under a join: audition each candidate start, pick the one where it's gone.
- New B-roll ids (Mixkit): 11138 croc lurking, 22160 croc open mouth, 32704 croc head, 4777 bees on hive,
  8597 bees entering hive, 11373 white goat, 34826 goat, 49334 river, 45547 african drum (dark).
- B-roll edge rule, checked by script before rendering: every b-roll `from`/`to` within 0.15 s of a piece edge must sit
  EXACTLY on it; a b-roll ending on a piece end gets `pad_out: 0.05` (else 1 frame of the old piece shows); two b-rolls
  back to back share the same time (no 0.06 s gap = 1-frame face sliver). Found in prince, croc, bees, flinch.
- A camera cut 0.1-0.3 s into a piece = 5-frame camera flicker (moscow 650.0, cut at 650.20): start the piece after the
  cut, even if a filler word ("Like,") goes with it.
- A doubled caption word ("AND AND") at a join = a word at the very edge of the previous piece: delete it from the
  aligned json (audio is fine).
- Batch delivered Dec 16: 1 prince, 2 head, 3 croc, 4 flinch, 5 moscow, 6 bees, 7 nuke, 8 unique (all tscheck PASS).

## Dec 16 — Dulude round 2 ("a lot of those were pretty bad … hook, hook, hook")
User feedback and what changed (all now defaults in `examples/dulude_c7/mk.py`):
- **Bell louder**: `start_bing` "586" at `start_bing_vol` **0.9** (was 0.6). The mix limiter keeps it from clipping.
- **Jittery frames — ROOT CAUSE**: the tribes upload repeats ~4 frames every second (dupes at frames 1, 5, 9, 13 of each
  second), so every clip froze for one frame every ~0.15 s. `dedupe.py` (called by render.py after the cut, spec
  `dedupe: true`, default on) finds repeated frames and replaces each with a DIS optical-flow in-between. It keeps the
  frame count and leaves the audio alone, and skips camera cuts (neighbour diff > 14). It does nothing on clean sources.
  ALWAYS run `c6/dupes.py CLIP` (frozen-frame detector) in QA: only the end card and natural stillness may show up.
- **Captions vs face**: person higher (`head_gap` 15, was 60) so captions sit on the chest. If captions still touch
  the face for more than 8 frames, `render_clear.py` re-renders the WHOLE clip (never per section) with
  `cap_style: "ghost"`: no box, Montserrat weight 700 (thinner), thin black outline and soft shadow, white words with
  the active word in a lightened accent. B-roll over the overlap is the other allowed fix.
- **Better clips = story beats with a payoff**: shocking custom (teeth knocked out with a rock, smoke shower, kidnapped
  bride), fear/danger (pitch-black jungle, lions you never hear), and absurd food (baboon hand). Weak: lectures and
  opinions without a concrete image. Hook = the most shocking concrete image in 2 short lines.
- **Disk**: the session disk allowance is small. Delete `build4_NAME` after each render passes, delete superseded
  sources and scratch previews, and use dedupe crf 14. A full disk silently kills renders and transcriptions.
- Mixkit 1080 downloads now return 403 for many IDs; `fetch_assets.py` falls back to 720 (fine for B-roll).
  Preview a frame sheet first: some stock (e.g. 8461 smoke) is almost black.
- **Word edges (Dec 16)**: run `wordedge.py WORDS EDL` before every render. It found 40+ edges sitting inside words
  across 8 new clips ("fine", "kidnapped", "degrees", "horrible" were clipped in the first drafts). Then audition the
  whole EDL and remove stutters with `audition.py` times on a short range (`[[a,b]]`). The aligner hides stutters.
- Don't open on a listener/profile shot while the HOST speaks (ghost v1). Open on the guest's biggest line.
- Mixkit stock is 16:9 and centre-cropped to 9:16: check the CROP (`crop=ih*9/16:ih`), not the full frame. The shower
  head in 20718 was cropped out entirely.
- An emoji pop must end before a B-roll starts (smoke v1: the rofl pop ran into the shower B-roll).
- Delivered Dec 16 (ranked): teeth, kidnap, smoke, jungle, cats, ghost, masai, unique (re-cut). Dropped baboon: it
  opened on a listener shot under the host's question and cut to the host mid-line; with both removed it ran under 15 s.
- Whisper mishears pronouns ("he says" for "she says"). Read the caption words against the story before rendering.

### Dec 16 (late): the "in-between frame" at joins — ROOT CAUSE (user: "a jump, an in-between when changing frames")
Three separate 1-frame bugs, all at edit-piece joins. Found with a `debug_frames` render (per-frame piece/shot/crop print):
1. **Float tie at the boundary.** `t = i/FPS` landed exactly on the piece offset (10.600 vs 10.6000001) -> `Map.src` returned
   the OLD piece -> the first frame of the new piece was framed with the old piece's crop. Fix: map with `t + 0.25/FPS`.
2. **Dedupe interpolated ACROSS a join.** The source repeats frames; a repeat right before a join on the same wide shot
   (diff < CUT) got an optical-flow blend toward the next piece = a morph frame. Fix: `dedupe.smooth(..., joins=...)` —
   a join is always a cut, repeats before it are held, never blended.
3. **B-roll edge 1 frame off a join** (broll_snap off) -> 1 frame of the speaker before the b-roll. Fix: edges within 3 frames
   of a join go ON the join, and b-roll windows sit on the frame grid (no float ties).
Also: `cut()` now forces exactly round(d*FPS) frames per piece.
QA: `cutframes.py` must show NO adjacent cut pairs (n, n+1) at the join frames. Pairs elsewhere = check by eye (hand motion, stock).

### Dec 19: Drive "too many downloads" + a disk smaller than the episode (Plaz campaign)
- Campaign files are shared to many clippers, so anonymous Drive quota is often gone. Ask the user to **Make a copy** in their
  Drive and send that link: fresh quota. (The Composio Drive connection still 403s on files it didn't create.)
- Download URL: fetch `https://drive.google.com/uc?export=download&id=ID`, take `uuid` from the warning page, then
  `https://drive.usercontent.google.com/download?id=ID&export=download&confirm=t&uuid=UUID`. It needs a Range header
  (`curl -r 0-`); HEAD/no-range returns an empty body. When quota is short, bounded ranges sometimes still pass: `rangecat.sh`.
- Disk smaller than the file: never store the episode. Stream it once: `curl -r 0- URL | ffmpeg -i pipe:0` -> audio.m4a
  (transcribe) + optional proxy. Then fetch ONLY the chosen moments at full res with `ffmpeg -ss A -i URL -t D` (HTTP seek),
  one region file per clip, and use region-relative times everywhere (c8/mk8.py).
- Brief says "real, unedited footage from the episode" -> no stock b-roll. Censor slurs/profanity in captions only (fixes).
- Listener cutaways under the guest's words when stock b-roll is banned: `cutaway_find.py SRC EDL REF_T` lists non-speaker
  runs (histogram vs a speaker frame); `cutaway_patch.py SRC OUT a,b,donor ...` swaps the picture in [a,b) for the speaker's
  own camera from a nearby donor span (audio untouched). Check the donor span is ALL speaker (run cutaway_find on it), widen
  windows ~0.05 s each side, re-run cutaway_find on the patched file: only the other person's OWN lines may remain.

## New container setup (Dec 21)
- `setup.sh` can fail building docopt (from num2words): run `pip install --upgrade setuptools` first, then install packages one by one.
- The start bell is Mixkit sfx 586: `fetch_assets.py` now fetches it into assets/sfx.
- The renderer is `render.py` (uses `editor.py`); the base spec template is `examples/base_spec.json` (end card + full-length music on).
- Mixkit tag pages can return a Cloudflare challenge. Direct video URLs (`assets.mixkit.co/videos/ID/ID-720.mp4`) still work, so keep a list of known IDs.
- mk9 pieces take an optional `{"emax"/"smin"}` clamp, so a piece can stop before a host-only shot starts. mk9 also flags any host shot left visible that is not under B-roll.
- Split-screen podcasts (host left / guest right): use `hook_focus` + `split_fit: 0.8` + `focus_cap: 0.62`. `focus_cap 0.3`
  zoomed about 1.7× into the guest half (forehead cut off, caption on the mouth). split_fit frames the half like a single camera.
- B-roll exits: `broll_hard: true` + `pad_out` >= 0.17 at 24 fps (pads under 3.2 frames get snapped back onto the join).
  The 2-frame fade-out showed one speaker frame without its layout (zoomed): a visible glitch.
- Camera maps from 2 fps sampling are fine for planning. Use frame-diff (d9/sw.py) for exact switch times.
- Caption `fixes` match on the word's Whisper start (`s_ws`), not the aligned `s`. mk9 converts this automatically.
- The aligner squeezes short words ("I", "we") into the previous word, which drops them at a cut. Always re-transcribe the
  rendered clip and compare it to the intended text. Fix with the piece's `{"s": ...}` / `{"e": ...}` overrides, using RMS to place them.

## Dec 22: Howard Lutnick campaign (brief overrides the house length rule)
- Brief rules: 30–90 s; ONLY the brief's approved moments (its example clips + timestamp list); Howard the main speaker;
  one story per clip; hook text in the first second; captions the whole clip; name line
  "Howard Lutnick | US Commerce Secretary" under the captions; calm music or none; no "drama" edits; only the 3 named
  videos (no stock B-roll); never splice his words into a new sentence. Cutting fillers, false starts, pauses and the
  host's interjections is fine; whole sentences can be dropped; the payoff line may be repeated as a cold open (brief example 1 does this).
- Positive framing only: no allegations, hostile questions or "destroyed" framing in hooks. Tragedy is never the selling point.
- Builder: `examples/lutnick_c10/mk10.py` + `clips10.py`. White sentence-case hook boxes (`hook_lines` all "white",
  `hook_max` 70); name line = `logo` PNG (cy 1640, width 720; captions stop above it); music 587 with `music_start` 30;
  `fill: true` + `fit` 1.0 + `split_fit` 1.0 + `hook_max` 50 + `hook_top` 150 + `chin_off` 190 + `bottom_fade` 220.
  The brief wants "full screen 9:16, no black bars". Any fit < 1, and any `drop`, shrinks or shifts the 16:9 frame and pads the
  gap with a dark blur, which reads as a black bar (fit 0.62 left ~15% dark at the bottom). `fill` (render.py, Dec 22) forces
  drop 0 and only allows zooming in. The compact hook then sits over the top of the hair, exactly like the brief's examples.
- Length check: mk10 prints the post-speed speech length and flags anything outside 30.5–88 s. The end card adds 0.75 s.
  Short stories use `speed` 1.05 instead of padding with extra material.
- `music_start`: the renderer's default (loudest point of the track) can start ~95 s into 587. A 35 s clip then runs into
  the track's fade-out and the end card goes near silent (-35 dB). Pin `music_start` so start + clip length stays clear of the fade.
- Gary-only camera shots under Howard's words: no stock allowed, so cover them with Howard LISTENING (mouth closed) from
  the same video, pre-cropped to 9:16 (`c10/stock/cov1.mp4` from 1848.3 s, `cov2.mp4` from 1860.1 s). Split pieces so a
  piece edge falls at the shot change, and pass the covered piece indices as `broll`.
- Whisper splits "25 %" and "$350 ,000" into two tokens. mk10 merges them into one caption word automatically.
- The small-model re-transcription can hallucinate words at the end of a clip ("Of course"). Re-check a doubtful tail
  with large-v3-turbo on the last 4 s before cutting anything.
- ALWAYS re-transcribe the rendered clip with large-v3-turbo (`c10/tools/txl.py`, kept as `examples/lutnick_c10/txl.py`).
  The aligner has no words for fillers ("okay?", "uh", "yep", "you know"), so a piece end silently runs on through them.
  This campaign caught 4 of those plus a clipped "sh" ("shredded" -> "dreaded") that the small model missed or misheard.
  Fix with `{"e": ...}` / `{"s": ...}` from the large model's word times, checked against RMS at 25–50 ms.
- Long renders: queue at most 2. Chain with `while pgrep -f "render_clear.py SPEC"`; grepping done.txt raced and started a 3rd.
- Delivered Dec 22 (Part 2): 1 never leaving 59 s, 2 they saved my life 53 s, 3 killed with kindness 35 s,
  4 $92 million 35 s, 5 Microsoft + Cisco 35 s. Not cut: dinner/double stake (3 Gary cutaways), hired 4,000 (too short), pivot, pick one thing.

## Dec 23: Lutnick round 2 — "follow OUR playbook, not the exemplar clips"
- User: the brief's example clips "look like shit". Copy the brief's RULES, never its LOOK. Our playbook layout wins unless the brief explicitly forbids it.
  So: big word captions in the MIDDLE under the chin (they were low at y~1500 and got covered by the app UI), our 2-line hook (white + yellow), no name line, no `fill`.
- Length for this campaign: 30–40 s (user), even though the brief allows 90. mk10 flags anything outside 30.5–39.2 s.
- "Stop zooming in": the episode has tight close-up cameras; `fill`/fit 1.0 blew them up. New spec `max_face_h` (render.py): each camera's
  fit = min(1, max_face_h / face height), floor `min_fit`, so every camera shows the same face size. Lutnick: max_face_h 720, min_fit 0.45.
- Gary-only shots under Howard's words: patch them ONCE in the source (`cutaway_patch.py ep.mp4 ep_patched.mp4 a,b,d ...`) with Howard listening
  from the same episode, then render from the patched file. No b-roll layer = no layout jump.
- Dec 23 (2) user: "the first 2–3 seconds aren't captivating — start in the high-intensity moment." EVERY clip opens COLD on its most intense
  complete sentence (2–4 s), then the story from the top: emotion ("my heart is exploding out of my chest... this is it"), a visceral line
  ("my insides were shredded"), the payoff phrase ("we were killed with kindness"), the big number ("I send $92 million out to the families"),
  or the vivid image ("20 18-wheelers with every piece of equipment known to mankind"). Never a setup line ("So my LA office...",
  "Right after 9/11 we have passwords", "Fidelity, the giant money manager"). If the cold-open line would play twice and it isn't the payoff, cut the later copy.
  Start the cold open on a clean word onset (10 ms RMS dip), not mid-"and".

## Dec 23: Dulude Pantelis round 3 (the BLUE-set episode = Drive 1jnvBvr..., d9/ep.mp4; the other Dulude podcast is off limits)
- New clips: court (journalist called him a predator -> standing up -> "she couldn't sleep thinking about my videos"),
  danger (are you scared a tribe will kill you -> "Nope, I know humans... no one is coming to pick you up"),
  change (personality set by 20, "the Pantelis I'm looking at, in 40 years, it's going to be you"), bored (bored = can't fall in love).
  Each opens cold on its most intense line. Host-only shots mapped with d9/sw.py + one frame per shot (d9/map2/*.png) -> H in clips9.py.
- MID-SCREEN CAPTIONS for this show (mk9 `MID` set): no `fit`; `max_face_h` 540, `min_fit` 0.45, `chin_off` 60 -> captions ~58% height.
  Old d9 layout (fit 0.8, chin_off 110) put them at ~88% = covered by the app UI. Never reuse it.
- Split-screen shots must match the single camera's face size (`split_fit` 0.52 here) or the fixed caption height lands on the mouth.
  But a pulled-back split crop is WIDER than the guest's half and showed the divider + a slice of the host.
  New `split_half: true` (render.py) crops ONLY the guest's half; the panel shrinks to fit with blurred sides. Check every split shot on the sheet.
- Missing emoji PNGs crash the render (snake, broken_heart, zzz): use names from assets/emoji only.
- render.py stops at "too long" (raw > 40 s before speed): trim in clips9, don't raise the cap.
- Dec 23 (2) user: "articulated a bit poorly... jump straight into the moment, no mumbling, no jumble in the beginning."
  Pick passages where the speaker is FLUENT (non-native speakers stutter a lot: "if you, if you're, if you're"). Before rendering,
  run the large model on the concatenated EDL audio (ffmpeg each piece -> one array -> transcribe) and read the first sentence:
  it must be a clean, complete, punchy statement ("You are your own person. You're not a couple. The couple doesn't exist.").
  No "basically", "you know", "like", restarts or a list-start in the first 3 s. Fewer, longer pieces beat many small jump cuts.
  Delivered round 4: couple, exclude (b-roll 4661 over the host shots under "everyone's not allowed in my love life"), workshop.
- Dec 24 Dulude round 5 (hate, self, trust): the per-piece large-model check passes, but the FULL-CLIP txl.py still catches
  fillers inside long pieces ("traits that, you know, are", "that, that, uh, predict"); prompt whisper with "Um, uh, that, that."
  to make it print disfluencies, cut on the RMS silence, and keep the first copy of a repeated word.
  Multi-range clips: merge the range word files into w2/NAME_m.aligned.json and set w="NAME_m" in the clip.

## Dec 29: Lutnick round 3 (All-In video = Drive 16BAZZ0Z..., d11/ep.mp4, 1920x1080, 104 min)
- The user said "same podcast as the previous one, same person" but the file was the Lutnick All-In interview, not Dulude: always look at
  a frame before assuming which campaign a new link belongs to.
- Brief = ONLY approved moments. All-In has two (1:37:33-1:38:16 wife/move to DC, 1:38:08-1:39:12 four kids) -> one "family" clip.
  Part 2 leftovers clipped: dinner (1:11-2:10, stop at 2:10), pivot (31:14-33:13), pick one thing (42:41-43:27). Skipped "hired 4,000"
  (same help-from-Wall-Street theme as fid/msft). Do-not-clip sections untouched.
- Other-source clip in mk10: symlink its words into c10/w2 (w="allin_family") and set extra={"src": ...}.
- All-In wide 3-shots: Howard sits far right; host-only two-shots go in G for the checker.
- c10/shots.txt mislabels Part 2 shots (dinner's four Gary-only shots were tagged H). Always check one frame per shot
  (accurate output-side -ss) before trusting it.
- Host interjections ("Right.") hide in the 0.1-0.5 s between Howard's words. The renderer (edl2.build3) re-derives piece edges
  from the WORD file (+0.12 s post pad), so a spec "e" override is not enough when the word's aligned end runs into the
  interjection: shorten that word's e/e_ws in the aligned json. Verify with txl.py on the RENDER, not on the raw EDL audio.
- speed 1.0 skips render.py's final re-encode and left a 0.1 s audio packet gap at the outro join (tscheck FAIL): use >= 1.02.

## Dec 30: Dulude round 7 (blue episode: goal, build)
- Last unmined Guillaume monologues: 1880-1938 (goal of a couple = change together) and 1597-1647 (love = selection, the building part).
- A b-roll inside the first 3.4 s is SKIPPED by render.py (broll_min_t) -> host shot left visible. mk9 now takes broll_min_t per clip;
  always grep the render log for "b-roll SKIPPED".
- When a word starts 1-2 frames inside a host shot, make that word its own piece and put it under the b-roll (pre-pad would flash the host).
