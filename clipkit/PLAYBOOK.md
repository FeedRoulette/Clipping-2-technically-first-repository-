# >>> USER PREFERENCES — READ FIRST (summary of every session so far, Dec 3) <<<
- Quality over quantity, but find EVERY strong moment. Clips 20–40 s MAX. Open ON the biggest moment (no build-up),
  fast pace, end on the payoff/reaction. Emotional/explosive moments win. Don't censor violence in films.
- ZERO clipped words — the user's hardest rule. Every cut: pauses.py (real silence) + probe.py (listen) ;
  rework if any first/last word comes back mangled. Never cut mid-shot: snap to camera cuts (scenedetect).
- Captions mid-screen (never low), MODEST size: cap_scale 0.68 default (user: big/thick captions were overpowering). Title near the top. Widescreen sources: "layout": "movie" (whole frame, blurred
  fill, never hard-crop faces). Vertical sources with burned-in captions: full-frame, "captions": false.
- NO slow-motion replays. No B-roll for films. Sound: impacts/risers for drama; soft for feel-good campaigns.
- ROTATE the look every batch (YouTube spam/zero-view jail): see "Batch log" lines. All 5 base looks used: use overrides.
- EVERY CLIP GETS ITS OWN LOOK (user, Dec 9: "they all have that red color scheme... they can't all look the same"):
  a different colour scheme + hook/caption font per clip. See LOOKS17 in examples/lacy_stream_v2_build.py.
- Streams: "stack" layout (facecam over gameplay/guest), captions in the gap - NEVER on his face. Read the WHOLE
  transcript of long VODs; picking from loudness scores alone missed the best moments.
- Campaign briefs: follow them, only provided footage, only true facts in titles.
- YouTube downloads are blocked from the cloud: ask for a Google Drive link. User is on iPad/phone.
- Check frames at 8–12 fps around every edit, not 1 fps. Can't hear audio: tell the user to listen.
- OPEN EVERY CLIP WITH A SMALL BELL DING on the first frame (user, Dec 7): sfx {"at_out": 0.0, "id": "931", "vol": 1.2}
  (vol 0.7 got buried when he talks from frame 1 - user could not hear it in the keyboard clip)
  (Mixkit "Service bell"; 586 "Attention bell ding" is the alternative).
- Streams: the money is in GIFT / BUYING moments where the streamer CRASHES OUT (yelling at ungrateful or greedy
  viewers, "$2,000 printer", "third monitor", "chose a raid over his girlfriend's gift"). Prioritise those.
- Never end on a word's tail: the last word must finish INSIDE a silence (clip 9 lost "chair" - 87.4 vs word end 87.66).

# ClipKit playbook — VLOG crazy moments (instructions for Claude)

You are the editor. The user sends a vlog (usually a Google Drive link) and wants short vertical clips of the
craziest moments: things going wrong, screams, crashes, near-misses, pranks, people losing it, wild reactions.
Everything stays **free** (no paid APIs). Read `STYLE.md` first (the user's rules). Deliver finished MP4s in the
chat, ranked best first. Quality over quantity: 0 clips is fine if nothing is good.

`PLAYBOOK_PODCAST.md` is the original podcast playbook. Its hard-won lessons on cuts, jitter, frame rate, face
safety and retention still apply. Read its "Hard-won lessons", "Frame rate", "JITTER ROOT CAUSES" and "Face is sacred"
sections once. Ignore its client-specific sections (20VC, iTrustCapital, crypto folder).

## 0. Setup (once per fresh environment)
```bash
cd clipkit && ./setup.sh     # pip deps, whisper models, Mixkit assets
```

## 1. Get the video
- Google Drive: `gdown <FILE_ID> -O work/` (ID = the part after `/d/`), rename to `work/src.mp4`.
- YouTube usually blocks cloud servers ("confirm you're not a bot"): ask for a Drive link. Never use mirror sites.
- The user is on an iPad: chat uploads cap at ~30 MB, so Drive links are the normal path.

## 2. Transcribe + scan for moments (BOTH: crazy moments are often not in the words)
```bash
python3 transcribe.py full work/src.mp4 work --vocab "Names, places"      # --lang auto if not English
python3 find_moments.py work/src.mp4 work                                 # -> work/moments.md + contact sheets
```
`find_moments.py` ranks seconds by LOUD (above the vlog's own normal level), SUDDEN (bang/crash onset), SCREAM
(loud + bright), MOTION (picture changing much faster than usual), CUTS (the creator already edited it hard) and
WORDS ("oh my god", "no way", swearing, laughing). Scores are hints. **Open every contact sheet** in `work/moments/`
(1 frame/s, timestamps burned in) and read the transcript around it. Also skim the full transcript yourself: a
calm-voiced "...and then the car caught fire" will not score loud.
Zoom in on a candidate: `python3 peek.py work/src.mp4 T peek.jpg --before 3 --after 3 --fps 6`.
Skip sponsor reads, intros, "smash that like button".

## 3. Pick moments
A crazy moment clip = **short build-up -> THE MOMENT -> reaction**. Score each candidate:
- Does something actually HAPPEN on screen (not just someone describing it)?
- Can a stranger get it with zero context in ~2 s? (If it needs "so earlier we..." it's out, or the hook text explains it.)
- Is there a reaction (scream, laugh, "BRO", stunned silence) after it?
- Is the payoff visible (we SEE the fall / the scare / the result)?
Keep only moments that pass all four. Rank by "would I send this to a friend".

## 4. Words for each moment
```bash
python3 transcribe.py range work/src.mp4 m1 START END work --vocab "names"     # words + times for captions
```
No speech in the moment? Leave `"words"` out of the spec: the clip just has no captions.
Forced alignment (`align.py`) is optional in vlog mode (raw cuts don't depend on exact word edges).

## 5. Write the spec (see `examples/vlog_spec.json`)
Vlog clips use `"edit": "raw"`: the segments play exactly as they happened. Nothing word-based is removed
(the crash, the scream, the silent second before the fall all stay).

| field | meaning |
|---|---|
| `edit` | `"raw"` (vlog). `"v3"` is the podcast word-level editor (removes fillers/pauses) - use it only for talky bits |
| `segments` | `[[start, end], ...]` source seconds, in order. Edges snap to the nearest quiet 10 ms (never inside a word) |
| `trim_dead` | e.g. `1.0`: cut quiet stretches longer than 1 s **only where the picture is calm too** (silent action stays). Also drops a dead opening/ending |
| `hook_lines` | 2 short lines `[[text, "white"/"yellow"/"red"], ...]`, title on screen the whole clip. Optional |
| `hook_emoji` | a file in `assets/emoji/` (skull, scream, exploding, flushed, eyes, rofl, police, siren, fire, ...) |
| `keywords` | UPPERCASE caption words to colour yellow |
| `emoji_pops` | `[{"at": source_time, "emoji": name}]` on the reaction |
| `punch` | `[{"at": t, "text": "BAM", "fx": true}]` white flash + boom; `"fx": true` adds the zoom punch + shake (genre-appropriate for impacts) |
| `replay` | `[{"from": a, "to": b, "speed": 0.5, "at": t, "zoom": 1.15, "audio": "deep", "label": "REPLAY"}]` slow-motion instant replay of [a, b], inserted at source time `at` (default `b`, right after it happens). `audio`: deep / keep / mute. `interp`: blend (default) / mci (smoother, slower, can warp) |
| `framing` | `auto` (default), `track`, `crop`, `fit`, `left`, `right` - see below |
| `framing_at` | `[{"from": a, "to": b, "mode": "fit"}]` override for part of the clip (source times) |
| `split` | `true` to allow the podcast-style stacked two-face layout (off by default in vlog mode) |
| `music` | optional `music/ID.mp3` + `music_db`. **Default: none** - the original sound is the moment |
| `calm` | default `true` (steady captions, no creep). `false` = old bouncy podcast effects |
| `max_len` | default 60 s in vlog mode (replays included) |
| `fixes`, `logo`, `theme`, `loop`, `broll` | same as podcast (see `PLAYBOOK_PODCAST.md` section 5) |

### Framing (16:9 vlog -> 9:16)
- **auto**: portrait source -> just scale. Shot with a person -> `track`. Shot with nobody (POV, scenery, action)
  -> `fit`. Two people far apart -> `fit` (unless `"split": true`).
- **track**: the crop follows the face (or the moving pixels when there's no face) along a smoothed path
  (~0.6 s, like a camera operator panning). Not per-frame jitter.
- **fit**: the whole frame, full width, under the title over a blurred copy of itself. Use it whenever cropping
  would cut out the action (car crash in a wide shot, someone falling at the edge of frame). Replays in fit
  mode zoom into the action (`zoom`).
- **left / right / crop**: fixed crop on one side / locked centre.
Check the frame grid: is THE MOMENT inside the visible picture at the frame it happens? If not, `framing_at` fit.

## 6. Check BEFORE rendering
```bash
python3 check2.py spec.json      # length (incl. replays), dead stretches trimmed / kept, caption text
```
"loud cuts" in vlog mode: fine when you cut ON a crash on purpose; otherwise move the edge into a pause.

## 7. Render and QA
```bash
python3 render.py spec.json
ffmpeg -i out/clip.mp4 -vf "fps=2,scale=180:320,tile=10x4" -frames:v 1 grid.png     # LOOK at it
python3 -I verify.py spec.json
```
verify in vlog mode prints: word match (info), freezes, judder, `DEAD STRETCH` (quiet AND nothing moving >= 1.5 s:
must be none), hook on screen, opening words, face never covered. Fix and re-render until clean.
You cannot hear audio: say so, and ask the user to listen to the first clip.

## Vlog rules learned so far
- Open INSIDE the action: first frame = something already happening or the line right before it ("watch this").
  The podcast stats hold here too: 50-60% of swipes happen in the first 3 s.
- Build-up max ~5-8 s. Viewers stay for the promise in the title, not for the walk to the skate park.
- The moment should land by ~40-60% of runtime, the replay right after it, then the reaction. End on the
  reaction or the laugh, not on "anyway, let's go".
- One replay per clip, 1.5-3 s of source at 0.5x. Two replays of the same thing = viewers swipe.
- A replay inserted right after the moment repeats the audio. If the reaction starts immediately, put the replay
  after the reaction's first beat (`"at"`) so the scream isn't cut off.
- Don't add stock B-roll to vlog moments: real footage only. Stock looks fake next to a real crash.
- Background music already in the vlog = copyright risk on re-upload. Prefer moments where it's quiet or
  mostly talking. Never add music over a moment whose sound IS the payoff.
- The `trim_dead` motion test compares a quiet stretch to the clip's own average motion. Look at the grid around
  every trim: a silent sneak-up or slow tension shot can be cut if the camera was very still.

## Scripted films / cinematic content (learned on "Kill The Robot To Survive", Nov 30)
- find_moments: on an edited film MOTION and CUTS fire on every second (it's all cuts). Trust LOUD / SCREAM /
  SUDDEN peaks and the transcript; a scripted twist is usually a quiet line ("Congratulations, the final human...").
- Best clip shape: the strongest LINE or the gun-in-your-face frame on frame 1, the shot (punch "fx" + BANG) by
  ~2 s, slow-mo replay of the muzzle flash, the announcement/consequence, end on the reaction ("WHAT?!").
- Find the exact shot frame by brightness jump (muzzle flash = one bright frame), not by the audio (score masks it).
- Spec for cinematic close-ups: `"framing": "track", "pullback": false, "max_drop": 330`. Pull-back shrank dark
  close-ups into black bars; unlimited drop shoved faces off-screen; no drop put the title over the eyes.
  `framing_at` fit ONLY on the exact wide shot (CCTV etc.), found with camera-cut times - never on face shots.
- verify "FACE NEVER COVERED: NO" is expected on full-bleed close-ups (title over hair, caption at the chin).
  Check the grid: eyes and mouth must be clear on the first 2 s.

## Sound design + big moments (spec fields, Nov 30)
- `"sfx": [{"at": src_t | "at_out": out_t, "id": "788", "vol": 0.8, "align": "peak", "reverse": true, "dur": 3}]`
  `align: peak` lands the sound's loudest moment on the frame; `reverse` on an impact = a riser INTO the hit.
  Drama pack (fetch_assets.py): 2908 trailer impact (frame 1), 788 big impact (shot / reveal), 788 reversed (riser),
  565 horror drum, 494 slow heartbeat (tension bed, use dur), 679 glitch suspense hit, 2951/1022 glitch, 1093 rewind,
  772 quick zoom impact. Mixkit's "784 reverse impact" is NOT a riser (hits at 0.15 s).
- `"glitch": [{"at": t, "dur": 0.3, "strength": 1}]` RGB split + slice tear (robot / reveal beats, frame 1 at 0.7).
  verify will report "HOOK missing" exactly at glitch frames - expected.
- `"push": [{"from": a, "to": b, "amount": 0.15}]` slow dramatic push-in during a reveal line.
- Recipe that worked: frame 1 = glitch + trailer impact + punch; heartbeat under the plea; reversed impact rising
  into the shot; big impact + drum + BANG punch on the shot frame; glitch hit + push-in on the announcement; impact
  + glitch on the final word; quick zoom impact on the reaction.
- Segment edge `[a, b, "exact"]`: no snapping (frame 1 right after a camera cut - a 3-frame sliver of the previous
  shot on frame 1 kills the hook).
- Master: limiter at 0.79 with 1 ms attack (auto-level OFF - it was pushing everything to 0 dBFS) and `adeclick`
  (YouTube rips have single-sample pops that spike after compression). Check: stereo sample max < 1.0.

## FILMS: use the movie layout (user feedback Dec 1: cropped close-ups were "appalling")
- Cropping a 16:9 film to 9:16 hides who is doing what. Use `"layout": "movie"`: the whole frame big in the middle
  (`movie_zoom` 1.3 trims a little off the sides, following the action), blurred/darkened copy of the shot behind,
  title right above (`hook_top` 330), captions ON the picture's lower edge (`cap_offset` -20), never at the bottom.
- Clip MANY scenes, not 2: a 30-min film has 8-12 clip-worthy scenes. Map the whole film first:
  contact sheets every 5 s, `sound_events.py` (PANNs: gunshot/scream/crying/explosion), `scenedetect detect-adaptive`,
  and the large-model transcript (`transcribe.py range src NAME 0 END`) - the small model drops whole scenes.
- Each clip = a complete mini-scene with enough context to follow (setup line -> the moment -> consequence).
- `trim_dead` cut the silent gun-to-the-head hold right before the click (motionless + quiet = "dead" to the
  algorithm, but it is the TENSION). Never use trim_dead across a suspense beat; place that pause by hand.
- Frame 1 must be the speaker of the first line: check the cut list for a camera switch just before the first
  word and start `"exact"` on it (clip 7 opened on the wrong face).
- Ten-ish complete scenes from a 31-min film, 23-38 s each, worked (Dec 1): rules, bleeds, 60 seconds, shot anyway,
  gun to own head, teacher pulls trigger, teacher begs, turned the gun, twist ending. Specs in examples/kill_the_robot/.

## ZERO CLIPPED WORDS - mandatory procedure (user rule, Dec 1: "if you cut a word even a little, everything gets reworked")
1. `python3 -I vocals.py SRC specs...` - Demucs separates the dialogue from the score; speech is measured on the voice stem.
2. `python3 -I smart_edges.py SPEC scenes.csv` - every cut goes into a measured run of VOICE silence (>= 0.12 s,
   0.10 s after the voice stops, 0.08 s before it starts), onto a camera cut when one falls there. Emotional scenes
   with no silence (sobbing): quietest voice point strictly between two words, >= 0.12 s / 0.10 s from them.
   Words closer than that = REFUSED: pick another pause (extend to the end of the outburst, start at the previous
   sentence). Never force it. Whisper stretches last words over silence - smart_edges caps them at 1.2 s.
3. `python3 -I edgecheck.py SPECS` - re-transcribes every piece alone. A CHECK is resolved ONLY by looking at the
   voice stem around that edge (silence before/after) - recognition differences are fine, clipping is not.
4. Opening impact sound peaks on frame 1 BEFORE the first word (a hit on top of the first word reads as a cut word).
5. Replays that contain speech: `"audio": "mute"` or end them before the word (a slowed half-word = a cut word).
6. Overlapping segments repeat audio: segments must not overlap after edge placement.
7. Captions must match what is SAID: check the large-model transcript against edgecheck's "heard" text.

## User feedback Dec 1 (latest)
- NO slow-motion replays in film clips ("they don't need a replay"). Don't use `replay` unless the user asks.
- Movie layout position: title top 220 px, picture top 590 px (picture centre ~985 px = middle of the screen),
  captions on the picture's lower edge. Now the renderer defaults for `"layout": "movie"`.

## Fast conversational audio (vlogs, interviews) - edges by LISTENING (Dec 2, memecoin-trader video)
- smart_edges' automatic placement struggles here: people talk into each other, Demucs puts crowd/phone voices in
  the voice stem, and the wav2vec2 aligner squeezes/shifts short words ("I", "so") in noisy audio.
- Procedure that worked (zero clipped words):
  1. `python3 -I pauses.py SPEC START END [MIN_MS]` - every real silence (voice stem >= 8 dB under the local floor for
     >= 30-60 ms; micro-pauses between fast words count) with the words around it. Pick edges BY MEANING.
  2. `python3 -I probe.py SRC start:T end:T ...` - transcribes exactly what a viewer hears after a start cut / before an
     end cut. A mangled first/last word ("fans" for "Sands", "loss" for "losses", "Bro" for the tail of "hours")
     means the cut clips it -> try the next silence. Only cuts that come back as whole words are used.
  3. Write them as `[a, b, "exact"]`, `"words": "full_large.words.json"` (Whisper times for captions), render.
- Labels in pauses.py use Whisper onsets and can be off by a word: the probe is the judge, not the label.
- Burned-in source subtitles: `"src_crop_bottom": 0.11` (movie layout) hides them and bottom-corner widgets.
- Prefer finishing the thought (run on to the next real pause) over cutting the last words of a sentence.

## ROTATE THE LOOK EVERY BATCH (user, Dec 2: channel likely "zero-view jailed" - same template every upload reads as spam)
- `"look": "classic" | "money" | "neon" | "comic" | "bold"` (or `{"base": "neon", "kw": [r,g,b], ...}` overrides).
  Each look = different title font + colours + box shape/tilt, caption font, highlight style (box vs recoloured word).
- Never reuse the previous batch's look. Log it here. Also vary the opening sound (2908 / 1143 / 788) per batch.
- Batch log: Kill The Robot (Dec 1) = classic / 2908.  Memecoin trader, FOMO (Dec 2) = money / 1143.
- Batch log: Live Nation x MDMotivator / David (Dec 2) = bold, no impact sounds (feel-good campaign), 4 clips.

## Campaign briefs (Clipfarm etc.) - Dec 2
- Read the brief (Google Doc export: `/export?format=txt`). Footage = ONLY the provided folder (Dropbox `dl=1` = zip).
- Keep separate stories separate (brief: David story vs Live Nation $1M donation). Required person in EVERY clip.
- Only true facts in titles. Feel-good: no sad-bait titles/emoji, no punches/gun-style impacts.
- Vertical sources with burned-in captions: `"layout": "inset", "captions": false` (whole frame under the title,
  blurred fill; no double captions). Wide 4K stage shots: movie layout + `"movie_x": [[from, to, x, zoom], ...]`
  to pin the crop on the speaker / screen.
- Several files that belong together: concat them into one source first (ffmpeg concat), transcribe that.
- User feedback Dec 3 (emotional campaign): 20-40 s MAX, open ON the emotional peak (the reveal / "no longer in a
  shelter" / tears), cut build-up, faster pace. Captions mid-screen, not low: vertical sources full-frame
  (`captions: false, reframe: false, pullback: false, hook_top: 150`), movie layout `movie_top 440, cap_offset -360`.
- Batch log: TJR 48 Hours in Vegas (Dec 3) = neon, opening 788. Next unused: comic.
- Batch log: Lacy Twitch stream (Dec 7) = comic, opening 2908. ALL 5 looks now used once: next batch = classic or money
  with overrides (e.g. {"base": "money", "palette": [[255,90,60]], "kw": [255,200,80]}) so it never repeats exactly.

## Long Twitch VODs (Dec 7)
- yt-dlp treats a still-recording VOD as live and downloads at 1x. Instead: `yt-dlp -f Audio_Only -g URL` -> playlist,
  then curl all .ts segments in parallel (xargs -P 32): 6 h of audio in ~25 s. Same playlist with /chunked/ = source
  video: download ONLY the segments around chosen moments.
- Transcribe long audio in 30-min chunks (one-shot whisper on 6 h died). Score = excited words + loudness spikes;
  then READ THE WHOLE TRANSCRIPT. Score-only picking FAILED (Dec 7: user rejected 3 clips from a 6 h stream - "there's
  no way these are the best moments"). The best stuff was people interactions (viewers on Discord call / 1v1s / gift
  segments), which score low on loudness. Read every line, list 20+ candidates, keep the 8-10 strongest.
- Chat replay is not available via yt-dlp.
- STREAM LAYOUT = "stack" (render.py compose_stack): crop panels out of the stream frame and stack them full width -
  Lacy's facecam on top, then gameplay / guest's Discord cam / the thing he reacts to. Panels are [x0,y0,x1,y1]
  fractions; measure them on a 10%-grid frame (drawgrid) AT THE CLIP TIMES (overlays move: facecam top-left in
  Discord scenes, left-middle in 1v1 build fights). "stack_at" switches panels by source time. Keep the 2nd crop
  clear of the facecam box. Spec: "layout": "movie", "stack": [...], "cap_below": true, "stack_gap": 116,
  "movie_top": 320, "hook_top": 70 -> captions sit in the gap between panels, never on a face. (Dec 11: user asked
  for everything higher and the panels closer; 150/400/150 was "too far apart" and the gameplay "too far down".)
- IRL full-cam shots: movie layout + "cap_below": true (captions under the picture). NEVER leave movie-layout
  captions on the picture's lower edge on a face-cam source: that is where the face is (Dec 7 complaint).
- Batch log: Lacy stream redo (Dec 7) = classic+overrides "Christmas red" (RubikMonoOne titles, Lexend captions,
  red/white), opening 2951 (digital glitch), hits 1143/772. Next: money or neon with overrides.
