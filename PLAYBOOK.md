
## Leaks found by verify (Dec 3, batch 2)
- The camera-switch snap used to EXTEND pieces up to 0.22s into "silence". The aligner had missed a mumbled "you know", so it leaked in. Pieces are now only ever trimmed, never extended.
- An aligner "I think" at a start was really "like, like". Always audition the first piece and start on a word after a real pause.
- Numbers split into tokens ("$20" + ",000") rendered as "$20". Comma tokens are now merged into the previous word.
- A mumbled "you know" glued onto the next word ("know|some", no gap) is missed by both the aligner and audition-of-the-piece. Only verify.py on the full render catches it. Fix: find the 10 ms energy dip just before the real word and cut there (Willie 1617.23 → 1617.38).

## JITTER root cause (Dec 3, user: "unwatchable")
- Video: every piece got its own face-centred x from the shot analysis (Willie 0.46/0.41/0.54/0.47). Webcam panels are cropped (min_fit), so the picture slid sideways up to ~250 px at every cut. Now one x for the whole clip (duration-weighted median, `lock_x`).
- Captions: re-placed per chunk by the face dodge and grown in 0.94→1. Now one fixed caption height for the whole clip, touching the chin from the locked layout, with no grow-in (`fixed_caps`). The dodge only runs during full-screen b-roll.
- Still to avoid: cutting tiny breaths (<0.4 s). Every cut is a head jump, so only cut real dead air, fillers or stutters, and merge contiguous pieces.
