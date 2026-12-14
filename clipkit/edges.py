"""edges.py snap|check EDL_JSON
snap : move every edge to the quietest 20 ms point in the gap between the edge word and its neighbour
       (aligned words + energy); prints the new EDL and flags gaps < 60 ms (continuous/overlapping speech).
check: re-transcribe every junction on its own (1.4 s each side) + the first/last second and print words
       with probabilities. A clipped word shows up as a fragment / low-prob word next to ||."""
import json, subprocess, sys
import numpy as np
SRC = "/tmp/claude-0/v2/mypip/src/pitch.mp4"
W = json.load(open("/tmp/claude-0/v2/mypip/work/aligned.json"))
W = [w for w in W if w["e"] > w["s"]]

def audio(a, b):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(0,a):.3f}", "-to", f"{b:.3f}", "-i", SRC, "-ac", "1",
                          "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768

def quietest(lo, hi):
    if hi - lo < 0.03: return (lo + hi) / 2, 0
    x = audio(lo - 0.01, hi + 0.01); n = 320; hop = 80
    best, bt = 1e9, (lo + hi) / 2
    for i in range(0, max(1, len(x) - n), hop):
        r = np.sqrt((x[i:i + n] ** 2).mean()) + 1e-9
        if r < best: best, bt = r, lo - 0.01 + (i + n / 2) / 16000
    return bt, 20 * np.log10(best)

def snap(edl):
    out, flags = [], []
    for a, b in edl:
        first = min((w for w in W if w["s"] >= a - 0.06), key=lambda w: w["s"])
        prev = max((w for w in W if w["s"] < first["s"] - 0.01), key=lambda w: w["s"], default=None)
        lo = prev["e"] if prev else first["s"] - 0.3
        hi = first["s"]
        if hi - lo > 0.5: lo = hi - 0.5
        na, da = quietest(lo, hi + 0.02)
        last = max((w for w in W if w["s"] < b - 0.02), key=lambda w: w["s"])
        nxt = min((w for w in W if w["s"] > last["s"] + 0.01), key=lambda w: w["s"], default=None)
        lo2 = last["e"] - 0.02
        hi2 = nxt["s"] if nxt else last["e"] + 0.3
        if hi2 - lo2 > 0.5: hi2 = lo2 + 0.5
        nb, db = quietest(lo2, hi2)
        if hi - lo < 0.06: flags.append(f"start {a}: tight gap {prev['w'] if prev else ''}|{first['w']} {hi-lo:.2f}s")
        if hi2 - lo2 < 0.08: flags.append(f"end {b}: tight gap {last['w']}|{nxt['w'] if nxt else ''} {hi2-lo2:.2f}s")
        out.append([round(na, 3), round(nb, 3)])
    return out, flags

def check(edl):
    from faster_whisper import WhisperModel
    m = WhisperModel("large-v3-turbo", device="cpu", compute_type="int8")
    def tx(au, cut=None):
        segs, _ = m.transcribe(au, language="en", word_timestamps=True, beam_size=5, condition_on_previous_text=False,
                               initial_prompt="Umm, so, uh, I- I don't, like, it's, it's not a- hmm.")
        o, put = [], cut is None
        for s in segs:
            for w in s.words:
                if not put and w.start >= cut - 0.02: o.append("||"); put = True
                t = w.word.strip(); o.append(t if w.probability >= 0.6 else f"?{t}?")
        return " ".join(o)
    a0, b0 = edl[0]
    print("START  ", tx(audio(a0, min(b0, a0 + 1.6))))
    for (a, b), (c, d) in zip(edl, edl[1:]):
        x = audio(max(a, b - 1.4), b); y = audio(c, min(d, c + 1.4))
        print(f"{b:8.2f}|{c:<8.2f}", tx(np.concatenate([x, y]), len(x) / 16000))
    a, b = edl[-1]
    print("END    ", tx(audio(max(a, b - 1.6), b)))

if __name__ == "__main__":
    mode, f = sys.argv[1], sys.argv[2]
    E = json.load(open(f))
    keys = sys.argv[3:] or list(E)
    for k in keys:
        print("==", k)
        if mode == "snap":
            e, fl = snap(E[k]); E[k] = e
            for x in fl: print("  FLAG", x)
            print(" ", json.dumps(e))
        else:
            check(E[k])
    if mode == "snap": json.dump(E, open(f.replace(".json", "_snap.json"), "w"), indent=0)
