# ClipKit — your podcast-to-viral-clips kit

Everything needed to make the same clips again in a brand-new chat: the code, fonts, 3D emoji, face-detection
model, your style rules, and a playbook that tells Claude exactly how to work. 100% free.

## How to use it in a new chat (pick up exactly where you left off)
1. Upload `clipkit.zip` in the new chat (or give Claude this GitHub repo).
2. Paste this message:

> Unzip clipkit.zip. Read ALL of clipkit/PLAYBOOK.md, clipkit/STYLE.md and clipkit/RETENTION_PLAN.md before doing
> anything - they are my rules and every lesson learned. Run clipkit/setup.sh. Then clip this podcast: <Google Drive
> link>. Requirements (if any): <Notion link>. Quality over quantity, 0 clips is fine if nothing is good. Follow the
> playbook exactly: strongest line first, persistent title, captions under the chin, never cover the face, lots of
> B-roll (never over the hook), no jitter (render at source fps, CALM on), no cut words, no fillers, no dead air,
> reference-style sound design. Run verify.py on every clip and fix anything it flags before sending me the MP4s.

3. Claude downloads the episode, transcribes it, picks the best moments, renders, verifies and sends the MP4s.

## What's inside
- `PLAYBOOK.md` – step-by-step workflow and every lesson learned (read by Claude)
- `STYLE.md` – your rules: hooks at the top, big words like "CEO", one story per clip, 15–35 s, etc.
- `render.py`, `editor.py` – the clip maker (captions, hook, B-roll, emoji, sound effects, music, framing)
- `transcribe.py`, `check.py` – transcription and the pre-render quality check
- `fetch_assets.py` – downloads the free Mixkit music / sound effects / stock footage (their licence doesn't allow
  shipping the raw files in a zip, so they're re-downloaded automatically)
- `assets/` – fonts (SIL Open Font License), Microsoft Fluent 3D emoji (MIT), YuNet face model (MIT)
- `examples/example_spec.json` – a real clip spec
