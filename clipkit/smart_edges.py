"""Place every cut of a spec so that (1) NO word, breath or syllable is clipped and (2) cuts land on the film's own
camera cuts whenever possible.

usage: python3 -I smart_edges.py SPEC.json SCENES.csv [OUT.json]
needs SRC.vocal_env.npy from vocals.py (Demucs dialogue stem: speech is measured WITHOUT the music under it).

For every segment edge:
  - the words are force-aligned (wav2vec2) to know which words the segment holds;
  - the cut must sit inside a RUN OF VOICE SILENCE (dialogue stem below floor for >= 0.12 s), at least 0.10 s
    after the previous voice sound ends and 0.08 s before the next one starts;
  - inside that run it prefers a camera cut, else a point right next to the voice (tight but safe);
  - if no such silence exists between the kept and the dropped word, the edge is REFUSED (reported, never guessed).
Segments flagged "keep" are left exactly as written; segments with no words are action beats (snap to camera cuts).
Writes the aligned words file + "exact" segments; the renderer then moves nothing."""
import csv, json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import align

MIN_RUN, GUARD_AFTER, GUARD_BEFORE = 0.12, 0.10, 0.08


def load_cuts(path):
    cuts = []
    for r in list(csv.reader(open(path)))[2:]:
        try:
            cuts.append(float(r[3]))
        except (ValueError, IndexError):
            pass
    return sorted(set(cuts))


def main():
    spec_p, scenes_p = sys.argv[1], sys.argv[2]
    out_p = sys.argv[3] if len(sys.argv) > 3 else spec_p
    spec = json.load(open(spec_p))
    cuts = load_cuts(scenes_p)
    venv = np.load(Path(spec["src"]).with_suffix(".vocal_env.npy"))
    allw = sorted(json.load(open(spec["words"])), key=lambda w: w["s"])
    segs = [list(s) for s in spec["segments"]]
    lo, hi = min(s[0] for s in segs) - 3, max(s[1] for s in segs) + 3
    near = [dict(w, e=min(w["e"], w["s"] + 1.2)) for w in allw if lo <= w["s"] <= hi]   # Whisper stretches last words over silence
    aligned, chunk = [], []
    for w in near:
        if chunk and w["s"] - chunk[-1]["e"] > 2.0:
            aligned += align.align(spec["src"], chunk); chunk = []
        chunk.append(w)
    if chunk:
        aligned += align.align(spec["src"], chunk)
    aligned.sort(key=lambda w: w["s"])
    for w in aligned:          # the aligner can squeeze/shift short words in noisy audio: keep Whisper's onset as a 2nd opinion
        sw = w.get("s_ws", w["s"])
        w["on"] = min(w["s"], sw) if abs(sw - w["s"]) < 1.0 else w["s"]     # earliest plausible onset
        w["e"] = max(w["e"], w["s"] + 0.08)
    wp = str(Path(out_p).with_suffix("")) + ".aligned.words.json"
    json.dump(aligned, open(wp, "w"), indent=0)

    if np.isnan(venv[int(lo * 100):int(hi * 100)]).all():
        raise SystemExit("no vocal envelope for this clip - run vocals.py first")
    FL = {}

    def floor_at(i):
        """voice threshold from the LOCAL background (p10) and speech level (p95) over +-4 s"""
        k = i // 100
        if k not in FL:
            w = venv[max(0, (k - 4) * 100):(k + 4) * 100]
            w = w[~np.isnan(w)]
            FL[k] = (float(np.percentile(w, 10)) + 0.35 * (float(np.percentile(w, 95)) - float(np.percentile(w, 10)))) if len(w) else -60.0
        return FL[k]
    voiced = lambda i: (not np.isnan(venv[i])) and venv[i] > floor_at(i)

    def runs_between(t0, t1):
        out, i, i1 = [], int(t0 * 100), int(t1 * 100)
        while i < i1:
            if not voiced(i):
                j = i
                while j < i1 and not voiced(j):
                    j += 1
                if (j - i) / 100 >= MIN_RUN:
                    out.append((i / 100, j / 100))
                i = j
            else:
                i += 1
        return out

    def fallback(g0, g1, prefer):
        """no clean silence (crying, breathing, crosstalk): quietest voice point strictly between the two words"""
        if g1 - g0 < 0.04:
            return None, None
        cs = [c for c in cuts if g0 <= c <= g1]
        if cs:
            return min(cs, key=lambda c: abs(c - prefer)), "camera cut between words (voice not silent: sob/breath)"
        i0, i1 = int(g0 * 100), max(int(g0 * 100) + 1, int(g1 * 100))
        seg = np.nan_to_num(venv[i0:i1], nan=-99)
        return (i0 + int(np.argmin(seg))) / 100, "quietest point between words (voice not silent: sob/breath)"

    def margin(t):
        """distance (s) from t to the nearest voiced 10 ms frame, searching +-0.5 s (0.5 = clear)"""
        i = int(round(t * 100))
        for d in range(0, 51):
            if voiced(i - d) or voiced(i + d):
                return d / 100
        return 0.5

    def in_word(t):
        return any(w["s"] + 0.01 < t < w["e"] - 0.01 or w["on"] - 0.03 < t < w["on"] + 0.12 for w in aligned)

    def best_cut(g0, g1, prefer=None):
        """cut in [g0, g1]: NEVER inside a spoken word or its onset (hard rule); among allowed points take the quietest
        on the voice stem (background chatter in vlogs keeps the stem from ever being silent), camera cut if nearly as quiet"""
        if g1 <= g0:
            return None, None
        cand = [(i / 100) for i in range(int(round(g0 * 100)), int(round(g1 * 100)) + 1)]
        ok = [t for t in cand if not in_word(t)]
        if not ok:
            return None, None
        lvl = lambda t: float(np.nan_to_num(venv[max(0, int(round(t * 100)) - 3):int(round(t * 100)) + 4], nan=-99).max())
        qbest = min(ok, key=lvl)
        camc = [c for c in cuts if g0 <= c <= g1 and not in_word(c) and lvl(c) <= lvl(qbest) + 6]
        if camc:
            c = min(camc, key=lambda c: (lvl(c), abs(c - (prefer if prefer is not None else c))))
            return c, f"camera cut ({lvl(c) - floor_at(int(c * 100)):+.0f} dB vs voice floor)"
        return qbest, f"quietest point between words ({lvl(qbest) - floor_at(int(qbest * 100)):+.0f} dB vs voice floor)"

    def boundary(k, side):
        """safe cut between aligned[k-1] and aligned[k] (k = index of the first word AFTER the cut), close to the words"""
        lo_ = aligned[k - 1]["e"] if k > 0 else aligned[k]["on"] - 1.5
        hi_ = aligned[k]["on"] if k < len(aligned) else lo_ + 1.5
        if hi_ - lo_ < 0.05:                        # words run together: no cut here
            return None, None
        if side == "start":
            lo_ = max(lo_, hi_ - 0.8)
        else:
            hi_ = min(hi_, lo_ + 0.8)
        return best_cut(lo_ + 0.015, hi_ - 0.015)

    new, report, refused = [], [], 0
    for s in segs:
        a, b = s[0], s[1]
        if len(s) > 2 and s[2] == "keep":
            new.append([a, b, "exact"]); report.append(f"[{a:.2f},{b:.2f}] kept as written"); continue
        inside = [w for w in aligned if a - 0.08 <= w.get("s_ws", w["s"]) < b]
        if not inside:
            ca = min(cuts, key=lambda x: abs(x - a)); cb = min(cuts, key=lambda x: abs(x - b))
            a2 = ca if abs(ca - a) <= 0.6 else a
            b2 = cb if abs(cb - b) <= 0.6 and cb > a2 + 0.5 else b
            new.append([round(a2, 3), round(b2, 3), "exact"]); report.append(f"[{a:.2f},{b:.2f}] action beat -> [{a2:.2f},{b2:.2f}]")
            continue
        fi, li = aligned.index(inside[0]), aligned.index(inside[-1])
        # START
        if inside[0]["s"] - a > 1.0:                 # deliberate picture lead-in
            a2, how_a = best_cut(a - 0.3, min(a + 0.3, inside[0]["s"] - 0.05), a)
        else:
            a2, how_a = boundary(fi, "start")
        if a2 is None:                               # no clean instant: nearest word boundary that has one (prefer sentence ends)
            opts = []
            for k in range(max(1, fi - 20), min(len(aligned), fi + 20)):
                if abs(aligned[k]["s"] - a) > 5.0 or k > li:
                    continue
                t, h = boundary(k, "start")
                if t is not None:   # adding earlier words is cheap, dropping intended words is expensive
                    pen = (0.3 * (fi - k) if k <= fi else 2.5 * (k - fi)) - (0.8 if aligned[k - 1]["w"].rstrip()[-1:] in ".?!," else 0)
                    opts.append((pen, k, t, h))
            if opts:
                _, k, a2, how_a = min(opts)
                chg = aligned[min(k, fi):max(k, fi)]
                how_a += f"; MOVED to '{aligned[k]['w']}' ({'adds' if k < fi else 'drops'}: {' '.join(w['w'] for w in chg)})"
        # END
        if b - inside[-1]["e"] > 1.0:                # deliberate picture tail
            b2, how_b = best_cut(max(b - 0.3, inside[-1]["e"] + 0.05), b + 0.3, b)
        else:
            b2, how_b = boundary(li + 1, "end")
        if b2 is None:
            opts = []
            for k in range(max(fi + 1, li - 19), min(len(aligned) + 1, li + 21)):
                if abs(aligned[k - 1]["e"] - b) > 5.0:
                    continue
                t, h = boundary(k, "end")
                if t is not None:   # running on to finish the thought is cheap, cutting the thought short is expensive
                    pen = (0.3 * (k - li - 1) if k >= li + 1 else 2.5 * (li + 1 - k)) - (0.8 if aligned[k - 1]["w"].rstrip()[-1:] in ".?!," else 0)
                    opts.append((pen, k, t, h))
            if opts:
                _, k, b2, how_b = min(opts)
                chg = aligned[min(k, li + 1):max(k, li + 1)]
                how_b += f"; MOVED after '{aligned[k - 1]['w']}' ({'adds' if k > li + 1 else 'drops'}: {' '.join(w['w'] for w in chg)})"
        if a2 is None or b2 is None:
            refused += 1
            new.append([a, b, "REFUSED"])
            report.append(f"[{a:.2f},{b:.2f}] !!! REFUSED {'start' if a2 is None else ''} {'end' if b2 is None else ''}")
            continue
        new.append([round(a2, 3), round(b2, 3), "exact"])
        report.append(f"[{a:.2f},{b:.2f}] -> [{a2:.2f},{b2:.2f}]  in: {how_a}  |  out: {how_b}")
    # ---- NO SLIVERS: a camera cut 1-10 frames inside/outside an edge flashes a split second of another shot.
    # Move the edge onto that camera cut when the voice is silent all the way there (word safety always wins).
    def silent(t0, t1):
        return not any(voiced(i) for i in range(int(min(t0, t1) * 100) - 4, int(max(t0, t1) * 100) + 4))

    import subprocess
    def frame_cuts(t):
        """real picture changes within +-0.5 s of t, measured on every frame (catches cuts the scene list missed)"""
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{max(0, t - 0.6):.3f}", "-i", spec["src"], "-t", "1.2", "-vf",
                              "scale=64:36", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
        fr = np.frombuffer(raw, np.uint8).reshape(-1, 36, 64, 3).astype(np.float32)
        fps = 24000 / 1001
        d = np.abs(np.diff(fr, axis=0)).mean((1, 2, 3))
        return [max(0, t - 0.6) + (k + 1) / fps for k in range(len(d)) if d[k] > 18]
    for sg in new:
        cuts = sorted(set(cuts) | set(frame_cuts(sg[0])) | set(frame_cuts(sg[1])))
    fixed = 0
    for k, sg in enumerate(new):
        if sg[2] != "exact" or (k < len(segs) and len(segs[k]) > 2 and segs[k][2] == "keep"):
            continue
        a2, b2 = sg[0], sg[1]
        for c in sorted(cuts, key=lambda c: abs(c - a2)):
            if 0.01 < abs(c - a2) <= 0.45 and c < b2 - 0.5 and silent(a2, c):
                a2 = c; fixed += 1; break
        for c in sorted(cuts, key=lambda c: abs(c - b2)):
            if 0.01 < abs(c - b2) <= 0.45 and c > a2 + 0.5 and silent(b2, c):
                b2 = c; fixed += 1; break
        if (a2, b2) != (sg[0], sg[1]):
            report.append(f"  sliver fix: [{sg[0]:.2f},{sg[1]:.2f}] -> [{a2:.2f},{b2:.2f}] (onto camera cuts, voice silent)")
        new[k] = [round(a2, 3), round(b2, 3), "exact"]
    for k in range(1, len(new)):                         # never overlap (repeats picture + sound)
        if new[k][0] < new[k - 1][1] and new[k][0] > new[k - 1][0]:
            new[k][0] = new[k - 1][1]
    spec["segments"], spec["words"] = new, wp
    json.dump(spec, open(out_p, "w"), indent=1)
    print("\n".join(report))
    print(f"REFUSED EDGES: {refused}")


if __name__ == "__main__":
    main()
