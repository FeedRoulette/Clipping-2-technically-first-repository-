"""Voice-only loudness map with Demucs (htdemucs, Meta, free): separates dialogue from score/sfx so cut points can be
placed in REAL speech silence even when music plays under every line.
usage: python3 -I vocals.py SRC spec1.json [spec2.json ...]
-> SRC.vocal_env.npy : 10 ms dB envelope of the vocal stem over the whole source (NaN outside separated windows)."""
import json, subprocess, sys
from pathlib import Path
import numpy as np
import torch
from demucs.pretrained import get_model
from demucs.apply import apply_model

SR = 44100


def main():
    src = sys.argv[1]
    wins = []
    for p in sys.argv[2:]:
        for s in json.load(open(p))["segments"]:
            wins.append([max(0.0, s[0] - 4), s[1] + 4])
    wins.sort()
    merged = []
    for a, b in wins:
        if merged and a <= merged[-1][1] + 2:
            merged[-1][1] = max(merged[-1][1], b)
        else:
            merged.append([a, b])
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src],
                               capture_output=True, text=True).stdout)
    outp = Path(src).with_suffix(".vocal_env.npy")
    env = np.load(outp) if outp.exists() else np.full(int(dur * 100) + 1, np.nan, np.float32)
    torch.set_num_threads(4)
    model = get_model("htdemucs"); model.eval()
    vi = model.sources.index("vocals")
    for a, b in merged:
        if not np.isnan(env[int(a * 100):int(b * 100)]).any():
            continue
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{a:.3f}", "-to", f"{b:.3f}", "-i", src, "-ac", "2", "-ar",
                              str(SR), "-f", "f32le", "-"], capture_output=True).stdout
        x = torch.from_numpy(np.frombuffer(raw, np.float32).copy().reshape(-1, 2).T)
        ref = x.mean(0)
        xn = (x - ref.mean()) / (ref.std() + 1e-8)
        with torch.no_grad():
            out = apply_model(model, xn[None], device="cpu", split=True, overlap=0.25, progress=False)[0]
        voc = (out[vi] * (ref.std() + 1e-8) + ref.mean()).mean(0).numpy()
        hop = SR // 100
        n = len(voc) // hop
        db = 20 * np.log10(np.sqrt((voc[:n * hop].reshape(n, hop) ** 2).mean(1)) + 1e-7)
        i0 = int(round(a * 100))
        env[i0:i0 + n] = db[:len(env) - i0]
        print(f"  vocals {a:.1f}-{b:.1f}s done", flush=True)
    np.save(outp, env)
    print("wrote", outp)


if __name__ == "__main__":
    main()
