"""Find candidate CRAZY MOMENTS in a long vlog: the transcript alone misses them (a crash, a scream, someone falling,
the group losing it), so this scans the sound and the picture too.

Signals (each is measured against the video's OWN normal level around that time, so a loud vlog isn't all "crazy"):
  LOUD      - level jumps well above the surrounding baseline (yelling, screaming, crowd, crash)
  SUDDEN    - a sharp onset: quiet -> very loud within half a second (bang, crash, jump-scare)
  SCREAM    - loud AND bright (energy high up in the spectrum, sustained) = screams / shrieks
  MOTION    - the picture changes much faster than usual (running, chaos, whip pans, a fall)
  CUTS      - lots of edit cuts close together (the creator already edited this bit hard = something happened)
  WORDS     - excited words in the transcript ("oh my god", "no way", "bro", "run", swearing, laughing)

usage:
  python3 find_moments.py VIDEO OUT_DIR [--transcript OUT_DIR/full.json] [--top 30] [--min-gap 25]
writes OUT_DIR/moments.md (read it), OUT_DIR/moments.json, and OUT_DIR/moments/NN_<time>.jpg contact sheets
(1 frame per second from 10 s before to 6 s after the peak) - LOOK at the sheets before choosing.
"""
import argparse, json, os, re, subprocess
import numpy as np

EXCITED = {  # phrase -> weight
    "oh my god": 2.0, "oh my gosh": 1.5, "omg": 1.5, "what the": 2.0, "no way": 2.0, "holy": 1.5, "oh no": 2.0,
    "run": 1.0, "go go": 1.5, "help": 1.5, "stop": 1.0, "wait wait": 1.5, "bro": 0.7, "dude": 0.7, "yo": 0.5,
    "crazy": 1.0, "insane": 1.0, "dead": 0.8, "dying": 1.0, "scared": 1.0, "screaming": 1.5, "why": 0.4,
    "fuck": 1.5, "fucking": 1.2, "shit": 1.2, "damn": 0.8, "jesus": 1.0, "let's go": 1.5, "lets go": 1.5,
    "nah": 0.6, "bruh": 1.0, "ow": 1.0, "ouch": 1.5, "ahh": 1.5, "ah": 0.6, "whoa": 1.5, "woah": 1.5, "wow": 0.8,
    "haha": 1.2, "hahaha": 1.5, "laughing": 1.2, "laughs": 1.2, "screams": 2.0, "[laughter]": 1.5,
}


def fmt(t):
    return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{int(t % 60):02d}" if t >= 3600 else f"{int(t // 60)}:{int(t % 60):02d}"


def baseline(x, hz, win_s=60.0, block_s=5.0):
    """slow-moving robust baseline: median per block, then median of neighbouring blocks, interpolated."""
    b = max(1, int(block_s * hz))
    n = len(x) // b + 1
    meds = np.array([np.median(x[k * b:(k + 1) * b]) if len(x[k * b:(k + 1) * b]) else np.nan for k in range(n)])
    meds = np.where(np.isnan(meds), np.nanmedian(meds), meds)
    r = max(1, int(win_s / block_s / 2))
    sm = np.array([np.median(meds[max(0, k - r):k + r + 1]) for k in range(n)])
    return np.interp(np.arange(len(x)), np.arange(n) * b + b / 2, sm)


def audio_features(video):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", video, "-vn", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                         capture_output=True).stdout
    a = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    hop = 1600                                                  # 10 frames per second
    n = len(a) // hop
    fr = a[:n * hop].reshape(n, hop)
    db = 20 * np.log10(np.sqrt((fr ** 2).mean(1)) + 1e-6)
    spec = np.abs(np.fft.rfft(fr * np.hanning(hop), axis=1))
    freqs = np.fft.rfftfreq(hop, 1 / 16000)
    hi = spec[:, freqs > 2000].sum(1) / (spec.sum(1) + 1e-9)    # share of energy above 2 kHz (screams, shrieks)
    return db, hi


def video_features(video, fps=5):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", video, "-vf", f"fps={fps},scale=96:54,format=gray",
                          "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    prev, mot, cut = None, [], []
    while True:
        buf = p.stdout.read(96 * 54)
        if len(buf) < 96 * 54:
            break
        g = np.frombuffer(buf, np.uint8).reshape(54, 96).astype(np.float32)
        if prev is None:
            mot.append(0.0); cut.append(0.0)
        else:
            d = np.abs(g - prev)
            mot.append(float(d.mean()))
            cut.append(1.0 if d.mean() > 35 or abs(g.mean() - prev.mean()) > 40 else 0.0)
        prev = g
    p.wait()
    return np.array(mot), np.array(cut)


def per_second(x, hz, n_sec, how=np.max):
    out = np.zeros(n_sec)
    for s in range(n_sec):
        seg = x[int(s * hz):int((s + 1) * hz)]
        out[s] = how(seg) if len(seg) else 0.0
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("out")
    ap.add_argument("--transcript", default=None, help="full.json from transcribe.py full (adds the WORDS signal)")
    ap.add_argument("--top", type=int, default=30)
    ap.add_argument("--min-gap", type=float, default=25.0, help="seconds between two candidates")
    ap.add_argument("--no-sheets", action="store_true")
    a = ap.parse_args()
    os.makedirs(f"{a.out}/moments", exist_ok=True)
    tr = a.transcript or (f"{a.out}/full.json" if os.path.exists(f"{a.out}/full.json") else None)

    print("audio...", flush=True)
    db, hi = audio_features(a.video)
    n_sec = int(len(db) / 10) + 1
    base = baseline(db, 10)
    spread = max(3.0, float(np.median(np.abs(db - base))) * 1.5)
    loud = np.clip((db - base) / spread, 0, 6)                      # in "spreads" above normal
    onset = np.zeros_like(db)
    for k in range(5, len(db)):
        onset[k] = db[k] - db[k - 5:k].min()                          # rise within 0.5 s
    sudden = np.clip((onset - 15) / 6, 0, 3)
    hib = baseline(hi, 10)
    bright = np.clip((hi - hib) / max(0.03, float(np.median(np.abs(hi - hib))) * 3), 0, 3)
    scream = np.where(loud > 1.2, bright, 0)
    scream = np.convolve(scream, np.ones(4) / 4, "same")             # sustained, not a click

    print("video...", flush=True)
    mot, cut = video_features(a.video)
    if len(mot):
        mb = baseline(mot, 5)
        ms = max(1.0, float(np.median(np.abs(mot - mb))) * 1.5)
        motion = np.clip((mot - mb) / ms, 0, 5)
        cuts = np.convolve(cut, np.ones(15), "same")                  # cuts within 3 s
    else:
        motion, cuts = np.zeros(1), np.zeros(1)

    words_s = np.zeros(n_sec)
    sents = []
    if tr and os.path.exists(tr):
        J = json.load(open(tr))
        sents = J.get("sents", [])
        ws = J.get("words", [])
        toks = [(w["s"], re.sub(r"[^a-z\[\]' ]", "", w["w"].lower()).strip()) for w in ws]
        for i, (t, w) in enumerate(toks):
            two = (w + " " + toks[i + 1][1]) if i + 1 < len(toks) else w
            for ph, wt in EXCITED.items():
                if (" " in ph and two == ph) or w == ph:
                    if 0 <= int(t) < n_sec:
                        words_s[int(t)] += wt
            if i > 0 and w and w == toks[i - 1][1] and len(w) > 1 and t - toks[i - 1][0] < 1.0:   # "no no no", "go go"
                words_s[min(n_sec - 1, int(t))] += 0.4
        for s_ in sents:
            if s_["text"].count("!") and 0 <= int(s_["s"]) < n_sec:
                words_s[int(s_["s"])] += 0.5 * s_["text"].count("!")

    F = {"LOUD": per_second(loud, 10, n_sec), "SUDDEN": per_second(sudden, 10, n_sec),
         "SCREAM": per_second(scream, 10, n_sec), "MOTION": per_second(motion, 5, n_sec),
         "CUTS": per_second(cuts, 5, n_sec), "WORDS": np.clip(words_s, 0, 4)}
    W = {"LOUD": 1.0, "SUDDEN": 1.0, "SCREAM": 1.2, "MOTION": 0.6, "CUTS": 0.25, "WORDS": 0.7}
    inst = sum(W[k] * F[k] for k in F)
    score = np.convolve(inst, np.ones(5), "same")                     # 5 s of sustained chaos beats one click

    picks, taken = [], np.zeros(n_sec, bool)
    for s in np.argsort(-score):
        if len(picks) >= a.top or score[s] <= 0:
            break
        if taken[max(0, int(s - a.min_gap)):int(s + a.min_gap)].any():
            continue
        lo, hi_ = max(0, s - 2), min(n_sec, s + 3)
        peak = int(lo + np.argmax(inst[lo:hi_]))
        picks.append(peak)
        taken[s] = True

    out, md = [], ["# Candidate moments (ranked)\n",
                   f"Video: {a.video}  |  {fmt(n_sec)} long  |  transcript: {'yes' if sents else 'NO (run transcribe.py full first for WORDS)'}\n",
                   "Scores are hints, not verdicts: LOOK at each contact sheet and read the transcript lines. "
                   "Many 'loud' peaks are just music or a car horn.\n"]
    for rank, pk in enumerate(picks, 1):
        lo, hi_ = max(0, pk - 3), min(n_sec, pk + 4)
        why = []
        for k in F:
            v = float(F[k][lo:hi_].max())
            if v * W[k] >= 0.8:
                why.append((v * W[k], f"{k} {v:.1f}"))
        why = [w for _, w in sorted(why, reverse=True)]
        win = [max(0.0, pk - 15.0), min(float(n_sec), pk + 8.0)]
        lines = [f"[{fmt(s_['s'])}] {s_['text']}" for s_ in sents if s_["e"] > pk - 20 and s_["s"] < pk + 10]
        sheet = f"{a.out}/moments/{rank:02d}_{fmt(pk).replace(':', 'm', 1).replace(':', 'm')}s.jpg"
        if not a.no_sheets:
            ss = max(0, pk - 10)
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(ss), "-i", a.video, "-t", "16", "-vf",
                            "fps=1,scale=320:-2,drawtext=text='%{pts\\:hms\\:" + str(ss) + "}':x=6:y=6:fontsize=20:"
                            "fontcolor=yellow:box=1:boxcolor=black@0.6,tile=4x4", "-frames:v", "1", sheet],
                           capture_output=True)
            if not os.path.exists(sheet):                              # drawtext unavailable: plain sheet
                subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(ss), "-i", a.video, "-t", "16", "-vf",
                                "fps=1,scale=320:-2,tile=4x4", "-frames:v", "1", sheet], capture_output=True)
        out.append({"rank": rank, "peak": pk, "score": round(float(score[pk]), 2), "why": why, "window": win,
                    "sheet": sheet, "transcript": lines})
        md.append(f"\n## #{rank}  {fmt(pk)}  ({pk} s)   score {score[pk]:.1f}")
        md.append(f"- why: {', '.join(why) or 'mixed weak signals'}")
        md.append(f"- suggested window: {win[0]:.0f} - {win[1]:.0f} s (refine with transcribe.py range + peek.py)")
        md.append(f"- sheet: {sheet}  (1 frame/s, {fmt(max(0, pk - 10))} to {fmt(pk + 6)}, read left->right, top->bottom)")
        if lines:
            md.append("- said:\n" + "\n".join(f"    {l}" for l in lines[:10]))
    json.dump({"moments": out, "score": [round(float(x), 2) for x in score]}, open(f"{a.out}/moments.json", "w"))
    open(f"{a.out}/moments.md", "w").write("\n".join(md) + "\n")
    print(f"wrote {a.out}/moments.md with {len(out)} candidates")


if __name__ == "__main__":
    main()
