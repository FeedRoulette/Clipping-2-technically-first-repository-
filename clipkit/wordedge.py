"""wordedge.py WORDS.aligned.json EDL.json -> lists every piece edge that sits inside a word (report only).
END inside a word that started >0.1 s earlier  => the word is CUT: extend the end to the word end (+0.04, stay before
the next word).  A word starting in the last 0.1 s before an end => a sliver of the next word leaks: decide by ear.
A word straddling a START => a partial word opens the piece.  Always re-audition after fixing; the aligner merges
stutters ("she's she's", "they they") into one word, so stutters need audition.py times, not aligned times."""
import json, sys
w = sorted(json.load(open(sys.argv[1])), key=lambda x: x["s"]); edl = json.load(open(sys.argv[2]))
for a, b in edl:
    for x in w:
        if x["s"] < b - 0.1 and x["e"] > b + 0.005: print(f"CUT   end {b:.2f} inside '{x['w']}' {x['s']:.2f}-{x['e']:.2f}")
        elif b - 0.1 <= x["s"] < b < x["e"]: print(f"LEAK  end {b:.2f} catches start of '{x['w']}' {x['s']:.2f}")
        if x["s"] < a - 0.04 < x["e"] - 0.06: print(f"PART  start {a:.2f} inside '{x['w']}' {x['s']:.2f}-{x['e']:.2f}")
print("checked", len(edl), "pieces")
