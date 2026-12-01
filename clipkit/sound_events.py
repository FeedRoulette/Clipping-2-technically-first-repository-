"""Sound-event map of a whole video with PANNs (CNN14 trained on Google AudioSet, 527 classes, free, CPU OK).
Finds what loudness alone can't: Gunshot, Screaming, Crying, Shout, Explosion, Slap, Glass breaking, Laughter...
usage: python3 sound_events.py VIDEO OUT_DIR [--hop 0.5]
writes OUT_DIR/sound_events.json (per-window scores) and prints a timeline of the dramatic events."""
import argparse, json, subprocess
import numpy as np

EVENTS = {  # what we care about -> AudioSet labels that count for it
    "GUNSHOT": ["Gunshot, gunfire", "Machine gun", "Cap gun", "Artillery fire"],
    "EXPLOSION": ["Explosion", "Burst, pop", "Boom"],
    "SCREAM": ["Screaming", "Shout", "Yell", "Battle cry", "Whoop", "Children shouting"],
    "CRYING": ["Crying, sobbing", "Whimper", "Wail, moan", "Baby cry, infant cry"],
    "IMPACT": ["Slap, smack", "Thump, thud", "Smash, crash", "Bang", "Whack, thwack", "Breaking", "Glass", "Shatter"],
    "LAUGH": ["Laughter", "Giggle", "Belly laugh", "Chuckle, chortle"],
    "ALARM": ["Siren", "Alarm", "Buzzer", "Beep, bleep"],
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("out")
    ap.add_argument("--hop", type=float, default=0.5)
    ap.add_argument("--win", type=float, default=1.0)
    a = ap.parse_args()
    from panns_inference import AudioTagging, labels
    sr = 32000
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", a.video, "-vn", "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                         capture_output=True).stdout
    x = np.frombuffer(raw, np.float32)
    win, hop = int(a.win * sr), int(a.hop * sr)
    starts = list(range(0, max(1, len(x) - win), hop))
    at = AudioTagging(checkpoint_path=None, device="cpu")
    idx = {k: [labels.index(l) for l in v if l in labels] for k, v in EVENTS.items()}
    rows = []
    B = 64
    for b in range(0, len(starts), B):
        batch = np.stack([x[s:s + win] for s in starts[b:b + B]])
        clip, _ = at.inference(batch)
        for k, s in enumerate(starts[b:b + B]):
            sc = {ev: float(clip[k, ids].max()) for ev, ids in idx.items() if ids}
            top = labels[int(np.argmax(clip[k]))]
            rows.append({"t": round(s / sr, 2), **{e: round(v, 3) for e, v in sc.items()}, "top": top})
        print(f"  {min(len(starts), b + B)}/{len(starts)}", end="\r", flush=True)
    json.dump(rows, open(f"{a.out}/sound_events.json", "w"))
    th = {"GUNSHOT": 0.25, "EXPLOSION": 0.3, "SCREAM": 0.3, "CRYING": 0.25, "IMPACT": 0.3, "LAUGH": 0.3, "ALARM": 0.3}
    print("\nEVENT TIMELINE (merged, strongest score):")
    for ev in EVENTS:
        hits, cur = [], None
        for r in rows:
            if r.get(ev, 0) >= th[ev]:
                if cur and r["t"] - cur[1] <= a.hop * 2:
                    cur[1], cur[2] = r["t"] + a.win, max(cur[2], r[ev])
                else:
                    if cur: hits.append(cur)
                    cur = [r["t"], r["t"] + a.win, r[ev]]
        if cur: hits.append(cur)
        if hits:
            print(f"  {ev:9s} " + "  ".join(f"{int(s // 60)}:{s % 60:04.1f}({p:.2f})" for s, e, p in hits))


if __name__ == "__main__":
    main()
