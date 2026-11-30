# ClipKit — vlog crazy moments -> viral vertical clips

Started as a podcast clipping kit, now set up for **vlogs**: finding and cutting the crazy moments (falls, crashes,
scares, pranks, people losing it) into 9:16 clips with a title, captions, an impact punch, a slow-motion instant
replay and the reaction. 100% free. The podcast workflow still works (`PLAYBOOK_PODCAST.md`).

## How to use it in a new chat
1. Give Claude this GitHub repo (or upload the zip).
2. Paste this message:

> Read ALL of clipkit/PLAYBOOK.md, clipkit/STYLE.md and clipkit/RETENTION_PLAN.md before doing anything. Run
> clipkit/setup.sh. Then clip the craziest moments from this vlog: <Google Drive link>. Quality over quantity, 0 clips
> is fine. Run find_moments.py AND read the transcript, look at every contact sheet, open inside the action,
> punch + slow-mo replay on the moment, end on the reaction, title on screen the whole clip, never cover a face,
> the action must be in frame. Run verify.py on every clip and fix anything it flags before sending me the MP4s.

## What's inside
- `PLAYBOOK.md` / `STYLE.md` – the vlog workflow and rules (read by Claude)
- `PLAYBOOK_PODCAST.md` / `STYLE_PODCAST.md` / `RETENTION_PLAN.md` – the original podcast playbook and every lesson learned
- `find_moments.py` – scans sound + picture + transcript for crazy moments, ranks them, makes contact sheets
- `peek.py` – timestamped frame grid around one moment (find the exact impact frame)
- `render.py`, `editor.py`, `edl2.py` – the clip maker: raw vlog cuts, replays, tracking / fit framing, captions,
  title, emoji, punches, sound design
- `transcribe.py` (`--lang auto` for non-English), `align.py`, `check2.py`, `verify.py`, `audition.py`, `fillercheck.py`
- `fetch_assets.py` – downloads the free Mixkit music / sound effects / stock footage (their licence forbids
  shipping the raw files, so they're re-downloaded)
- `assets/` – fonts (SIL OFL), Microsoft Fluent 3D emoji (MIT), YuNet face model (MIT), FSRCNN upscaler
- `examples/vlog_spec.json` (vlog) and `examples/example_spec.json` (podcast)
