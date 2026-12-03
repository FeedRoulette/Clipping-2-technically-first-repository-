
## Leaks found by verify (Dec 3, batch 2)
- The camera-switch snap used to EXTEND pieces up to 0.22s into "silence". The aligner had missed a mumbled "you know", so it leaked in. Pieces are now only ever trimmed, never extended.
- An aligner "I think" at a start was really "like, like". Always audition the first piece and start on a word after a real pause.
- Numbers split into tokens ("$20" + ",000") rendered as "$20". Comma tokens are now merged into the previous word.
