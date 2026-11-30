import json, subprocess, sys, re, difflib, os
import numpy as np
from faster_whisper import WhisperModel
sys.path.insert(0, os.path.dirname(__file__))
import editor as M, edl2, fillercheck
m = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8", cpu_threads=4)
norm = lambda s: re.sub(r"[^a-z0-9 ]", "", s.lower().replace("-", " ").replace("$", "")).split()
for spec_path in sys.argv[1:]:
    spec = json.load(open(spec_path))
    M.SRC = spec.get("src", M.SRC)
    RAW = spec.get("edit") == "raw"
    words = json.load(open(spec["words"])) if spec.get("words") else []
    if RAW:
        _, kept = edl2.build_raw(words, spec["segments"], 30, env=M._energy(), trim_dead=float(spec.get("trim_dead", 0)),
                                 motion=M.motion, log=lambda x: None)
    else:
      _, kept = edl2.build3(words, spec["segments"], 30, spec.get("drop_at", []), env=M._energy(), log=lambda x: None, trust_aligner=spec.get("trust_aligner", False))
    if spec.get("edl"):                  # hand-picked cut list: expect exactly the words inside it
        kept = [w for w in words if any(x <= (w["s"] + w["e"]) / 2 < y for x, y in spec["edl"])]
    want = norm(" ".join(w["w"] for w in kept))
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", spec["out"], "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
    a = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    segs, _ = m.transcribe(a, language="en", beam_size=5, condition_on_previous_text=False, vad_filter=False, word_timestamps=True)
    segs = list(segs)
    ws = [w for sg in segs for w in sg.words]
    got = norm(" ".join(s.text for s in segs))
    sm = difflib.SequenceMatcher(None, want, got)
    issues = [(op, " ".join(want[i1:i2]), " ".join(got[j1:j2])) for op, i1, i2, j1, j2 in sm.get_opcodes() if op != "equal"]
    print(f"== {os.path.basename(spec['out'])}: word match {sm.ratio()*100:.0f}%  differences: {issues}"
          f"{'  (vlog mode: info only - shouting, crosstalk and replays confuse this)' if RAW else ''}")
    # visual jumps: frame-difference spikes
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", spec["out"], "-vf", "scale=64:114,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    fr = np.frombuffer(p, np.uint8).reshape(-1, 114, 64).astype(np.float32)
    d = np.abs(np.diff(fr, axis=0)).mean((1, 2))
    med = np.median(d)
    jumps = int(((d > med * 4) & (d > 6)).sum())
    print(f"   visual jumps: {jumps} in {len(fr)/30:.1f}s (approx)")
    # freezes: picture stalls (frame holds) feel like the video "stopped" - flag any 0.2 s+ near-frozen run
    ofr = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=avg_frame_rate", "-of", "csv=p=0", spec["out"]], capture_output=True, text=True).stdout.strip().split("/")
    ofps = float(ofr[0]) / float(ofr[1])
    p2 = subprocess.run(["ffmpeg", "-v", "error", "-i", spec["out"], "-vf", "scale=128:228,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout
    f2 = np.frombuffer(p2, np.uint8).reshape(-1, 228, 128).astype(np.float32)
    d2 = np.abs(np.diff(f2, axis=0)).mean((1, 2))          # whole frame: a real freeze = picture AND captions identical
    dups = int((d2 < 0.05).sum())
    fz, run = [], 0
    for k, v in enumerate(list(d2) + [99]):
        if v < 0.05: run += 1
        else:
            if run >= 2: fz.append((round((k - run) / ofps, 2), round(k / ofps, 2)))
            run = 0
    print(f"   fps {ofps:.2f}  duplicate frames (judder): {dups}")
    print(f"   FREEZES (>=0.2s): {fz or 'none'}")
    if spec.get("edl") and spec.get("broll_max"):   # per-podcast rule (only when the spec sets it): b-roll share + min length
        tot = sum(b_ - a_ for a_, b_ in spec["edl"])
        br = sum(max(0.0, min(b_, x["to"]) - max(a_, x["from"])) for x in spec.get("broll", []) for a_, b_ in spec["edl"])
        print(f"   B-ROLL SHARE: {100 * br / tot:.0f}% {'OK' if br / tot <= spec['broll_max'] else 'TOO MUCH (max ' + str(int(spec['broll_max'] * 100)) + '%)'}   length {tot:.1f}s {'OK' if tot >= spec.get('min_len', 0) else 'TOO SHORT'}")
    # JITTER: picture switches per second + stutters (two picture jumps within 4 frames), face/caption band only
    pj = np.abs(np.diff(f2[:, 74:132, 12:116], axis=0)).mean((1, 2))
    big = [k for k in range(len(pj)) if pj[k] > 12]
    ev = [k for i_, k in enumerate(big) if i_ == 0 or k - big[i_ - 1] > 4]
    stut = [round(big[i_] / ofps, 2) for i_ in range(len(big) - 1) if 1 <= big[i_ + 1] - big[i_] <= 4]
    print(f"   JITTER: {len(ev) / (len(f2) / ofps):.2f} picture switches/s (target <= 1.5); stutter points: {stut[:12] or 'none'}"
          f"{'  (b-roll motion can trigger these - check strips)' if stut else ''}")
    # dead air: any stretch with no words (silence OR a dragged "uhhh") the viewer has to sit through
    dur = len(a) / 16000
    gaps = []
    if ws:
        if ws[0].start > 0.6: gaps.append((0.0, ws[0].start))
        for x, y in zip(ws, ws[1:]):
            if y.start - x.end > 0.6: gaps.append((x.end, y.start))
        if dur - ws[-1].end > 1.0: gaps.append((ws[-1].end, dur))
    fill = [(round(w.start, 1), w.word.strip()) for w in ws if re.sub(r"[^a-z]", "", w.word.lower()) in ("um", "uh", "uhm", "umm", "ah", "er", "hmm")]
    if RAW:
        # vlog: silence is fine while something HAPPENS. Dead = quiet audio AND a calm picture for 1.5 s+
        n10 = int(dur * 10)
        lv = np.array([20 * np.log10(np.sqrt((a[k * 1600:(k + 1) * 1600] ** 2).mean()) + 1e-9) for k in range(n10)])
        nz, ld = (np.percentile(lv, 10), np.percentile(lv, 95)) if len(lv) else (0, 0)
        quiet = lv < max(nz + 6, min(ld - 20, nz + 0.4 * (ld - nz))) if ld - nz > 12 else lv < nz - 1
        fm = np.concatenate([[0.0], d2])                    # per output frame picture change
        mv = np.array([fm[int(k / 10 * ofps):int((k + 1) / 10 * ofps) + 1].mean() if int(k / 10 * ofps) < len(fm) else 0 for k in range(n10)])
        calm = mv < max(1.0, np.median(mv) * 0.5)
        dead, run_ = [], 0
        for k, v in enumerate(list(quiet & calm) + [False]):
            if v: run_ += 1
            else:
                if run_ >= 15: dead.append((round((k - run_) / 10, 1), round(k / 10, 1)))
                run_ = 0
        print(f"   DEAD STRETCH (quiet + nothing moving >=1.5s): {dead or 'none'}   fillers heard: {fill or 'none'} (info)")
    else:
        print(f"   DEAD AIR (>0.6s): {[(round(x,1), round(y,1)) for x, y in gaps] or 'none'}   fillers heard: {fill or 'none'}")
        fillercheck.check(spec['out'], m=m)   # verbatim pass: catches the ums/uhs/'you know'/repeats normal Whisper hides
    # RETENTION GATES (learned from analytics: both weak clips fell off a cliff at 3.6s, the moment the hook vanished)
    hk = subprocess.run(["ffmpeg", "-v", "error", "-i", spec["out"], "-vf", "fps=2,crop=1080:200:0:240,scale=216:40,format=gray",
                         "-f", "rawvideo", "-"], capture_output=True).stdout
    hk = np.frombuffer(hk, np.uint8).reshape(-1, 40, 216).astype(np.float32)
    ref = hk[min(2, len(hk) - 1)]
    on = ref > 140                       # the hook's bright boxes/text only (background behind it may change: b-roll)
    loop_from = len(hk) / 2 - float(spec.get("loop", 0.45)) - 0.25      # the loop dissolve into frame 1 is not a missing hook
    gone = [round(k / 2, 1) for k in range(2, len(hk)) if k / 2 < loop_from and on.any() and np.abs(hk[k][on] - ref[on]).mean() > 40]
    if spec.get("hook_lines"):
        print(f"   HOOK ON SCREEN WHOLE CLIP: {'yes' if not gone else 'NO - missing at ' + str(gone[:8])}")
    else:
        print("   HOOK ON SCREEN WHOLE CLIP: no hook in this spec")
    first = [re.sub(r"[^a-z']", "", w.word.lower()) for w in ws[:3]]
    weak = first and first[0] in ("but", "so", "and", "because", "like", "yeah", "well", "um", "uh", "okay", "now", "then")
    rep3 = [w.word.strip() for w in ws if w.start < 5 and any(re.sub(r"\D", "", w.word) and re.sub(r"\D", "", w.word) == re.sub(r"\D", "", v.word) and v is not w for v in ws if v.start < 5)]
    print(f"   OPENING: first words {' '.join(first)!r}{'  WEAK OPENER (connector/filler) - start on the claim' if weak else ''}"
          f"{'  SELF-CORRECTION in first 5s: ' + str(rep3) if rep3 else ''}")
    fj = str(spec["out"]) + ".faces.json"
    if os.path.exists(fj):
        fl = json.load(open(fj))
        bad = len(fl["caption_on_face"]) + len(fl["hook_on_face"])
        nf, runs, cur = fl.get("speaker_shot_no_face", []), [], []
        for t_ in nf:                                      # 1-3 frame runs with no speaker = a wrong crop flashing at a camera cut
            if cur and t_ - cur[-1] > 0.06:
                runs.append(cur); cur = []
            cur.append(t_)
        if cur: runs.append(cur)
        flashes = [r[0] for r in runs if len(r) <= 3]
        print(f"   FLASH FRAMES (speaker missing 1-3 frames): {flashes or 'none'}")
        print(f"   FACE NEVER COVERED: {'yes' if not bad else 'NO'}  (caption on face {len(fl['caption_on_face'])} frames, "
              f"title on face {len(fl['hook_on_face'])} frames; speaker visible {fl['face_frames']}/{fl['frames']} frames)")
    else:
        print("   FACE NEVER COVERED: unknown (no .faces.json - render with current renderer)")
