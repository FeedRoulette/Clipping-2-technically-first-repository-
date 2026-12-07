"""Synthesise UI sound effects (free, no downloads): camera shutter, mouse click, swoosh.
usage: python3 sfxgen.py OUTDIR   -> shutter.mp3 click.mp3 swoosh.mp3 (48 kHz stereo)"""
import sys, subprocess, numpy as np
from scipy.signal import butter, sosfilt
SR = 48000
rng = np.random.default_rng(7)

def bp(x, lo, hi, o=4): return sosfilt(butter(o, [lo, hi], "band", fs=SR, output="sos"), x)
def hp(x, f, o=2): return sosfilt(butter(o, f, "high", fs=SR, output="sos"), x)
def lp(x, f, o=2): return sosfilt(butter(o, f, "low", fs=SR, output="sos"), x)

def tick(dur, f_res, decay, bright=1.0, thump=0.0):
    n = int(dur * SR); t = np.arange(n) / SR
    burst = rng.standard_normal(n) * np.exp(-t / 0.0015)                    # 1.5 ms transient
    ring = np.sin(2 * np.pi * f_res * t + rng.uniform(0, 6)) * np.exp(-t / decay)
    ring2 = np.sin(2 * np.pi * f_res * 1.73 * t) * np.exp(-t / (decay * 0.6)) * 0.5
    body = np.sin(2 * np.pi * 180 * t) * np.exp(-t / 0.012) * thump
    return hp(burst, 1500) * bright + 0.5 * ring + 0.35 * ring2 + body

def place(buf, x, at):
    i = int(at * SR); buf[i:i + len(x)] += x[:len(buf) - i]

def shutter():
    b = np.zeros(int(0.32 * SR))
    place(b, tick(0.08, 3200, 0.010, 1.2, 0.6), 0.005)                    # mirror up / first curtain
    n = int(0.06 * SR); t = np.arange(n) / SR                              # short mechanical whirr between
    place(b, bp(rng.standard_normal(n), 900, 2600) * 0.12 * np.sin(np.pi * t / t[-1]), 0.02)
    place(b, tick(0.10, 2600, 0.014, 1.0, 0.9) * 0.85, 0.085)              # second curtain / mirror down
    return b

def click():
    """BIG clicky mouse click (user Dec 7): chunky plastic press with body + a crisp release"""
    b = np.zeros(int(0.16 * SR))
    press = tick(0.06, 1700, 0.009, 1.4, 1.2) + 0.6 * tick(0.06, 3900, 0.004, 0.8, 0.0)
    place(b, press, 0.002)                                                  # press: low-mid plastic body + snap
    place(b, (tick(0.05, 2300, 0.006, 1.0, 0.6) + 0.4 * tick(0.05, 4400, 0.003, 0.6, 0)) * 0.7, 0.068)   # release
    return b

def swoosh(d=0.42):
    n = int(d * SR); t = np.arange(n) / SR; u = t / d
    x = rng.standard_normal(n)
    out = np.zeros(n); seg = 1024                                           # band sweeps up then down (air rushing past)
    for k in range(0, n, seg):
        c = 500 + 3500 * np.sin(np.pi * min(1, (k + seg / 2) / n)) ** 1.5
        out[k:k + seg] = bp(x[max(0, k - 2048):k + seg], c * 0.6, min(c * 1.6, 20000), 2)[-len(out[k:k + seg]):]
    env = np.where(u < 0.6, (u / 0.6) ** 2.2, ((1 - u) / 0.4) ** 1.6)      # swells, peaks at 60 % (the cut), dies fast
    return out * env

def write(x, path, pan=None):
    x = x / (np.max(np.abs(x)) + 1e-9) * 0.89
    if pan is not None:
        l, r = x * np.cos(pan * np.pi / 2), x * np.sin(pan * np.pi / 2); st = np.stack([l, r], 1)
    else:
        st = np.stack([x, x], 1)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
                    "-c:a", "libmp3lame", "-q:a", "2", path], input=st.astype(np.float32).tobytes(), check=True)

if __name__ == "__main__":
    o = sys.argv[1]
    write(shutter(), f"{o}/shutter.mp3"); write(click(), f"{o}/click.mp3")
    s = swoosh(); write(s, f"{o}/swoosh.mp3", pan=np.linspace(0.25, 0.75, len(s)))
