"""Retention lint (Dec 19). Run BEFORE rendering a clip.
  python3 retention_lint.py WORDS.json EDL.json "HOOK LINE 1|HOOK LINE 2" [--speed 1.1]
WORDS: aligned words [{w,s,e}], EDL: [[start,end],...] source seconds.
Fails (exit 1) on: too long, hook text restated in the body, any phrase said twice,
abstract filler before the payoff, slow first word. See PLAYBOOK 'RETENTION RULES'."""
import json, re, sys

FILLER = ["believe in stuff", "it's crazy", "you know what i mean", "at the end of the day", "it is what it is",
          "to be honest", "if that makes sense", "long story short", "basically", "and stuff", "or whatever",
          "kind of thing"]


def norm(t):
    return re.sub(r"[^a-z0-9' ]", "", t.lower()).split()


def grams(ws, n=4):
    return {" ".join(ws[i:i + n]) for i in range(len(ws) - n + 1)}


def main():
    a = [x for i, x in enumerate(sys.argv[1:], 1) if not x.startswith("--") and sys.argv[i - 1] not in ("--speed", "--spec")]
    speed = float(sys.argv[sys.argv.index("--speed") + 1]) if "--speed" in sys.argv else 1.1
    W, E, hook = json.load(open(a[0])), json.load(open(a[1])), a[2] if len(a) > 2 else ""
    body = [w for a_, b_ in E for w in W if a_ <= (w["s"] + w["e"]) / 2 < b_]
    toks = norm(" ".join(w["w"] for w in body))
    dur = sum(b - a for a, b in E) / speed
    fails, warns = [], []
    if dur > 25: fails.append(f"too long: {dur:.1f}s (target 14-22, cap 25)")
    elif dur > 22: warns.append(f"long-ish: {dur:.1f}s")
    if dur < 12: warns.append(f"very short: {dur:.1f}s")
    hk = norm(hook.replace("|", " "))
    # output time of each token: hook text may QUOTE the opening line (said at 0-4 s), but restating it later = a leak
    tt, o = [], 0.0
    for a_, b_ in E:
        for w in W:
            if a_ <= (w["s"] + w["e"]) / 2 < b_:
                tt += [(o + w["s"] - a_) / speed] * len(norm(w["w"]))
        o += b_ - a_
    hg = grams(hk, 3)
    ov = sorted({" ".join(toks[i:i + 3]) for i in range(len(toks) - 2) if " ".join(toks[i:i + 3]) in hg and tt[i] > 4.0})
    if ov: fails.append(f"body restates the hook text after 4 s: {ov}")
    seen, rep = set(), set()
    for i in range(len(toks) - 3):
        g = " ".join(toks[i:i + 4])
        if g in seen: rep.add(g)
        seen.add(g)
    if rep: fails.append(f"said twice: {sorted(rep)}")
    txt = " ".join(toks)
    cut = int(len(txt) * 0.6)
    for f in FILLER:
        k = txt.find(f)
        if 0 <= k < cut: fails.append(f"filler before the payoff: '{f}'")
    if body and body[0]["s"] - E[0][0] > 0.35: warns.append(f"first word starts {body[0]['s'] - E[0][0]:.2f}s in")
    if "--spec" in sys.argv:
        sp = json.load(open(sys.argv[sys.argv.index("--spec") + 1]))
        # user Dec 19 (overrides the earlier no-end-card rule): "you're forgetting to put the follow for more insights thing"
        if sp.get("outro") is None: fails.append("no end card: spec needs outro {text: [FOLLOW FOR MORE, insights]}")
    for m in warns: print("WARN", m)
    for m in fails: print("FAIL", m)
    print("PASS" if not fails else "FAIL", f"{dur:.1f}s", " ".join(toks[:14]), "...")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
