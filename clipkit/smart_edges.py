"""Place every cut of a spec so that (1) no word is clipped and (2) cuts land on the film's own camera cuts.

usage: python3 -I smart_edges.py SPEC.json SCENES.csv [OUT.json]
  - force-aligns (wav2vec2 MMS, ~20 ms) every word around the clip's segments -> exact word starts/ends
  - each segment START moves into the silence before its first word: onto a camera cut if one falls in that
    gap, otherwise 0.18 s (or half the gap) before the word. Each END likewise after its last word (0.25 s tail).
  - segments with no speech (action beats) snap to the nearest camera cut within 0.6 s.
  - writes the aligned words file + "exact" segments (the renderer then moves nothing) and prints a cut report.
SCENES.csv = `scenedetect -i SRC detect-adaptive list-scenes -f scenes.csv` output."""
import csv, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import align

PRE, POST, MIN_IN, MIN_OUT = 0.22, 0.30, 0.12, 0.18   # never closer than MIN_IN before / MIN_OUT after a word


def load_cuts(path):
    cuts = []
    with open(path) as f:
        rows = list(csv.reader(f))
    for r in rows[2:]:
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
    allw = sorted(json.load(open(spec["words"])), key=lambda w: w["s"])
    segs = [list(s) for s in spec["segments"]]
    lo, hi = min(s[0] for s in segs) - 3, max(s[1] for s in segs) + 3
    near = [dict(w) for w in allw if lo <= w["s"] <= hi]
    # align in chunks between long pauses (keeps the CTC alignment local and accurate)
    aligned, chunk = [], []
    for w in near:
        if chunk and w["s"] - chunk[-1]["e"] > 2.5:
            aligned += align.align(spec["src"], chunk); chunk = []
        chunk.append(w)
    if chunk:
        aligned += align.align(spec["src"], chunk)
    aligned.sort(key=lambda w: w["s"])
    wp = str(Path(out_p).with_suffix("")) + ".aligned.words.json"
    json.dump(aligned, open(wp, "w"), indent=0)

    import editor as M, numpy as np
    M.SRC = spec["src"]; env = M._energy()

    def quietest(x0, x1):
        i0, i1 = int(x0 * 100), max(int(x0 * 100) + 1, int(x1 * 100))
        return (i0 + int(np.argmin(env[i0:i1]))) / 100

    def level(t):                                   # dB at the cut vs the loud speech around it
        i = int(t * 100); loc = env[max(0, i - 300):i + 300]
        return float(env[max(0, i - 2):i + 3].max() - np.percentile(loc, 90))

    def cut_in(a, b):
        c = [x for x in cuts if a <= x <= b]
        return c
    new, report = [], []
    for s in segs:
        a, b = s[0], s[1]
        if len(s) > 2 and s[2] == "keep":          # hand-placed, leave alone
            new.append([a, b, "exact"]); continue
        inside = [w for w in aligned if a - 0.08 <= w.get("s_ws", w["s"]) < b]
        if not inside:                                 # pure action beat: snap both ends to camera cuts
            ca = min(cuts, key=lambda x: abs(x - a)); cb = min(cuts, key=lambda x: abs(x - b))
            a2 = ca if abs(ca - a) <= 0.6 else a
            b2 = cb if abs(cb - b) <= 0.6 and cb > a2 + 0.5 else b
            new.append([round(a2, 3), round(b2, 3), "exact"]); report.append(f"[{a:.2f},{b:.2f}] action -> [{a2:.2f},{b2:.2f}]")
            continue
        f, l = inside[0], inside[-1]
        prev = [w for w in aligned if w["e"] <= f["s"] + 0.01 and w is not f and w["s"] < f["s"]]
        nxt = [w for w in aligned if w["s"] >= l["e"] - 0.01 and w is not l and w["s"] > l["s"]]
        pe = prev[-1]["e"] if prev else f["s"] - 1.5
        ns = nxt[0]["s"] if nxt else l["e"] + 1.5
        # START
        g0, g1 = pe + MIN_OUT, f["s"] - MIN_IN
        cs = cut_in(max(g0, f["s"] - 0.8), g1)
        if f["s"] - a > 1.0 and a >= g0:               # deliberate picture lead-in before the first line: keep it
            near_c = [x for x in cuts if abs(x - a) <= 0.6 and g0 <= x <= g1]
            a2, how_a = (min(near_c, key=lambda x: abs(x - a)), "lead-in, camera cut") if near_c else (quietest(a - 0.1, a + 0.1), "lead-in kept")
        elif cs:
            a2, how_a = cs[-1], "camera cut"
        elif g1 > g0:
            a2, how_a = quietest(max(g0, f["s"] - PRE - 0.15), g1), "word gap (quietest point)"
        else:
            a2, how_a = f["s"] - MIN_IN, "!!! NO SAFE GAP before (move this edge to another pause)"
        # END
        h0, h1 = l["e"] + MIN_OUT, ns - MIN_IN
        ce = cut_in(h0, min(h1, l["e"] + 0.8))
        if b - l["e"] > 1.0 and b <= h1:               # deliberate picture tail after the last line (action, reaction): keep it
            near_c = [x for x in cuts if abs(x - b) <= 0.6 and h0 <= x <= h1]
            b2, how_b = (min(near_c, key=lambda x: abs(x - b)), "tail, camera cut") if near_c else (quietest(b - 0.1, b + 0.1), "tail kept")
        elif ce:
            b2, how_b = ce[0], "camera cut"
        elif h1 > h0:
            b2, how_b = quietest(h0, min(h1, l["e"] + POST + 0.15)), "word gap (quietest point)"
        else:
            b2, how_b = l["e"] + MIN_OUT, "!!! NO SAFE GAP after (move this edge to another pause)"
        new.append([round(a2, 3), round(b2, 3), "exact"])
        la, lb = level(a2), level(b2)
        warn = "  !!! LOUD CUT (music/sfx ok, speech NOT ok - listen)" if max(la, lb) > -12 else ""
        report.append(f"[{a:.2f},{b:.2f}] -> [{a2:.2f},{b2:.2f}]  in: {how_a} {f['s'] - a2:.2f}s before '{f['w']}' ({la:+.0f}dB)"
                      f"  out: {how_b} {b2 - l['e']:.2f}s after '{l['w']}' ({lb:+.0f}dB){warn}")
    spec["segments"], spec["words"] = new, wp
    json.dump(spec, open(out_p, "w"), indent=1)
    print("\n".join(report))


if __name__ == "__main__":
    main()
