# ClipKit — your podcast-to-viral-clips kit

Everything needed to make the same clips again in a brand-new chat: the code, fonts, 3D emoji, face-detection
model, your style rules, and a playbook that tells Claude exactly how to work. 100% free.

## How to use it in a new chat (pick up exactly where you left off)
1. Upload `clipkit.zip` in the new chat (or point it at this GitHub repo, branch `claude/keen-faraday-ep31cg`).
2. Paste this message:

> Unzip clipkit.zip. FIRST read clipkit/handoff/HANDOFF.md, then all of clipkit/PLAYBOOK.md, clipkit/STYLE.md and
> clipkit/RETENTION_PLAN.md. They are my rules, every lesson learned, and the exact task we were on. Run
> clipkit/setup.sh. Then continue the current task in HANDOFF.md: fix everything in my feedback list and re-clip the
> First Press podcast with better moments. Quality over quantity, no jitter, no cut words, captions toward the middle,
> never on the face. Verify every clip and send them all together as one batch.

## What's inside
- `PLAYBOOK.md` – step-by-step workflow and every lesson learned (read by Claude)
- `STYLE.md` – your rules: hooks at the top, big words like "CEO", one story per clip, 15–35 s, etc.
- `render.py`, `editor.py` – the clip maker (captions, hook, B-roll, emoji, sound effects, music, framing)
- `transcribe.py`, `check.py` – transcription and the pre-render quality check
- `fetch_assets.py` – downloads the free Mixkit music / sound effects / stock footage (their licence doesn't allow
  shipping the raw files in a zip, so they're re-downloaded automatically)
- `assets/` – fonts (SIL Open Font License), Microsoft Fluent 3D emoji (MIT), YuNet face model (MIT)
- `examples/example_spec.json` – a real clip spec
