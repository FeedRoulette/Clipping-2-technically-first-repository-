# Retention Plan (APPROVED Nov 30)

## 1. What the analytics showed
Two posted clips: "We burned $10M" and "3 hours a week with his wife".
- Both graphs have the same shape: flat at about 110% until 3.6s, then a cliff to about 50% by 6.5s, then a slow slide to 15–25%.
- 3.6s is a timer in my renderer. At that exact moment it did three things:
  1. Removed the hook banner, so the viewer lost the promise that made them stop scrolling.
  2. Slid the shot upward, which is a visual jolt. Captions then sat on the speaker's mouth.
  3. Revealed the sponsor logos on the desk ("Model ML / Flex"), which makes the clip look like a cheap repost.
- Story errors on top of that:
  - "$10M": the hook promised "one shot left", but the clip never said what happened next. There was no payoff; it ended on self-reflection.
  - "Wife": it opened on "But now I spend... roughly 90... 80, 90 hours". That's a connector word plus a self-correction in the first 3 seconds, and the payoff came only at the end.
  - Earlier lesson (the $1K/Uzbekistan clip, 51% swiped): it opened on setup instead of the claim.
- The common thread: viewers leave when (a) the promise disappears, (b) the opening is setup or stumbling, (c) the payoff never comes or comes too late.

## 2. What the research says (vendor data; treated as rules of thumb, then checked on our own graphs)
- Viewed-vs-swiped-away is the #1 Shorts signal. Over 70% is healthy and 80%+ is strong. Clips under 60% rarely perform.
- Average % viewed and rewatches come next. Over 100% happens when viewers loop the clip.
- The first 2–3 seconds decide most of the drop-off. Opening with context, greetings or setup is the most cited mistake.
- Sweet spot is 15–30s, and storytelling clips can run to about 45s. Beyond that, drop-off rises unless the clip is exceptional.
- Payoff lands at 55–80% of runtime. End on the payoff or the reaction, never on explanation.
- On-screen payoff text should be 4–7 words. Captions: 1–3 words, highlighted, never covering the face.
- A visual change every 2–4s. One clear speaker owns the moment.
- The best moments have emotional energy: vulnerability, laughter, surprise, conflict, counter-intuitive claims. The smartest line is not necessarily the best clip.
- Loops: end on a line or beat that flows back into the first frame to push rewatches.
- Diagnosis method: find the steepest drop, map it to the exact frame, and fix that exact cause.

## 3. Changes ALREADY made to the toolkit (nothing rendered)
- The hook stays on screen for the whole clip, with no reframe jump.
- The bottom edge is darkened by default, so sponsor logos on the desk never show.
- New verify gates:
  - HOOK ON SCREEN WHOLE CLIP: tested on both bad clips, it flags them at exactly 3.5s.
  - OPENING: flags a connector or filler first word ("But / So / And / Now...") and number self-corrections in the first 5s.
- Earlier gates stay: frame-rate judder, freezes, dead air, verbatim fillers and stutters, and word match.

## 4. The new process for every podcast (what I will do, in order)
### A. Selection (quality over quantity)
1. Transcribe the full episode and score every candidate moment on five things:
   - emotion spike: vulnerability, laughter, anger, shock
   - one clear claim in the first sentence
   - complete arc: claim, tension, payoff
   - stands alone with no earlier context needed
   - payoff within about 30s
2. Keep only moments that score high on all five. If none qualify, I say so.
### B. Script the cut before touching video (one-page "cut sheet" per clip)
3. Line 1: the single most shocking line, spoken within 0–2s. No connector words, no setup, no self-correction.
4. Hook banner: 2 lines of 20 characters or fewer. Line 1 states the stakes and line 2 opens a curiosity gap that the clip pays off (e.g. "$10M GONE, ONE SHOT LEFT" / "HERE'S WHAT SAVED IT"). Never promise something the clip doesn't deliver.
5. Middle: only beats that raise tension. One number per beat. Cut recitals and asides.
6. Payoff at 55–80% of runtime, then end on it or on the reaction or laugh. No trailing explanation.
7. Where possible, the last line flows back into the first line (loop).
8. Length 15–35s. 45s maximum, and only for a story that earns it.
### C. Edit and render
9. The title (hook) stays on screen the WHOLE clip. The speaker is always the focus, and the title and captions NEVER cover the face for the entire clip. Emoji stickers and stamps are fine: they pop in for 1–2s and may overlap the face a little, but never fully cover it. This is enforced by the renderer, not by hand:
   - Every frame it detects the speaker's face.
   - It pushes the shot down so the face sits fully below the title.
   - It moves each caption below the chin (or above the head if there's no room).
   - It logs any frame where something overlaps a face. Verify shows "FACE NEVER COVERED: yes/NO", and a clip with NO is not sent.
10. LOTS of B-roll stays: it's a core part of the style and is not being cut.
    - B-roll on every concrete noun or number (money, phones, offices, football...), roughly every 3–5s.
    - B-roll is one of the main tools for the "visual change every 2–4s" rule, alongside speaker switches, reaction cutaways and zooms on same-camera cuts.
    - Rules: B-roll never covers the hook. Keep the speaker's face on screen for the first 1–2s so the opening line lands. Each B-roll shot must match the words being said.
11. Native source frame rate. Speed at most 1.03x. No word cut off, no dead air, no fillers.
12. Bottom fade on. No third-party logos or sponsor text visible.
### D. Quality gate before anything is sent (all must pass, or the clip is not sent)
13. Automated: word match, dead air, verbatim fillers and stutters, freezes and judder, hook on screen the whole clip, opening check.
14. Retention review: I write out a predicted retention risk per second:
    - What does the viewer see and hear at 0–3s, 3–8s, mid-clip and the end?
    - Any moment where the promise is unclear, the face is hidden, or nothing changes for more than 4s?
    If there's a risk, I fix it before sending.
15. A contact-sheet review of the first 8 seconds frame by frame (this is how I found the 3.6s cliff).
### E. Learn from every upload
16. When you send a retention graph, I find the steepest drop, map it to the frame, write the cause into PLAYBOOK.md, and fix it in the code so it never repeats.
17. I keep a scoreboard (clip, hook, opening line, length, % viewed, swipe rate) to learn what works for YOUR audience, not just generic advice.

## 5. What I need from you (optional, helps a lot)
- The retention graph and "viewed vs swiped away" number for your best-performing clip, so I can copy what worked.
- DECIDED: persistent title for the whole clip, with the speaker always the focus.

## 6. Already-sent clips made with the old renderer (hook vanishes at 3.6s)
- 14v4 (Higgsfield): I will not touch it, as you instructed.
- SG 7, 8 and 9 (NFL podcast): same flaw. I won't re-render them unless you say so.
