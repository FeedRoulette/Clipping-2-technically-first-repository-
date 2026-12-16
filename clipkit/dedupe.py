"""dedupe.py - repair sources that repeat frames (Dec 16: the 'tribes' upload repeats ~4 frames every second,
so every clip froze for a frame every ~0.15 s = constant micro-stutter).

smooth(src, out) decodes the cut video, finds frames that are copies of the previous one, and replaces each
copy with an optical-flow in-between of the frames around it. Frame count and timing stay identical, so the
audio (taken from the original cut file) stays in sync. Never interpolates across a camera cut.
Returns the path to decode video from (src itself when nothing needed fixing)."""
import subprocess, json, sys
import numpy as np
import cv2

DUP = 0.10      # mean abs diff on a 160x90 gray thumb: copies measure < 0.1, real motion > 0.13
CUT = 14.0      # bigger than this between the frames around a copy = camera cut -> leave as is


def _thumb(f):
    return cv2.cvtColor(cv2.resize(f, (160, 90), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY).astype(np.int16)


def _between(a, b, k, dis):
    """frame at fraction k (0..1) of the way from a to b, by flow computed at half resolution"""
    h, w = a.shape[:2]
    ga = cv2.cvtColor(cv2.resize(a, (w // 2, h // 2), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
    gb = cv2.cvtColor(cv2.resize(b, (w // 2, h // 2), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
    fab = cv2.resize(dis.calc(ga, gb, None), (w, h)) * 2.0
    fba = cv2.resize(dis.calc(gb, ga, None), (w, h)) * 2.0
    gx, gy = np.meshgrid(np.arange(w, dtype=np.float32), np.arange(h, dtype=np.float32))
    wa = cv2.remap(a, gx + k * fba[..., 0], gy + k * fba[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    wb = cv2.remap(b, gx + (1 - k) * fab[..., 0], gy + (1 - k) * fab[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    return cv2.addWeighted(wa, 1 - k, wb, k, 0)


def smooth(src, out, joins=()):
    joins = set(int(j) for j in joins)              # Dec 16: first frame of each edit piece - NEVER interpolate across one
    st = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries",
                                    "stream=width,height,r_frame_rate", "-of", "json", str(src)],
                                   capture_output=True, text=True).stdout)["streams"][0]
    W, H, R = st["width"], st["height"], st["r_frame_rate"]
    # pass 1: find the copies
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(src), "-vf", "scale=160:90,format=gray", "-f", "rawvideo", "-"],
                         capture_output=True).stdout
    th = np.frombuffer(raw, np.uint8).reshape(-1, 90, 160).astype(np.int16)
    d = np.abs(np.diff(th, axis=0)).mean(axis=(1, 2))
    dup = set((np.where(d < DUP)[0] + 1).tolist())
    # Dec 16 (user: "a jump, an in-between when changing frames"): the source edit flashes 1-2 frames of another
    # camera at some switches (a frame of the wide table between two close-ups). No real shot is that short, so a
    # run of <= 2 frames with a hard cut on BOTH sides is a stray: show the frame before it instead.
    stray = set()
    for i in range(1, len(th) - 1):
        for w in (1, 2):
            if i + w < len(th) and d[i - 1] > CUT and d[i + w - 1] > CUT and all(d[i + k] <= CUT for k in range(w - 1)):
                stray.update(range(i, i + w))
    dup -= stray
    dup -= joins
    if len(dup) < max(3, 0.03 * len(th)):        # clean source (e.g. the love episode): only strays to fix
        dup = set()
        if not stray:
            print(f"  dedupe: source is clean, no stray frames, skipped", flush=True)
            return src
    # pass 2: rebuild, frame count unchanged
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    dec = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(src), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE)
    enc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", R, "-i", "-",
                            "-an", "-c:v", "libx264", "-crf", "14", "-preset", "fast", "-pix_fmt", "yuv420p", str(out)], stdin=subprocess.PIPE)
    n = W * H * 3
    prev, pend, i, fixed, kept = None, 0, 0, 0, 0
    while True:
        buf = dec.stdout.read(n)
        if len(buf) < n:
            break
        f = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
        if i in stray and prev is not None:
            for _ in range(pend + 1):                           # copies waiting before it + the stray itself: hold
                enc.stdin.write(prev.tobytes())
            kept += pend; pend = 0; i += 1; continue
        if i in dup and prev is not None:
            pend += 1                                    # a copy: wait for the next real frame
        else:
            if pend:
                big = i in joins or np.abs(_thumb(prev) - _thumb(f)).mean() > CUT   # piece join = a cut even on the same wide shot
                for j in range(1, pend + 1):
                    if big:
                        enc.stdin.write(prev.tobytes()); kept += 1
                    else:
                        enc.stdin.write(_between(prev, f, j / (pend + 1), dis).tobytes()); fixed += 1
                pend = 0
            enc.stdin.write(f.tobytes())
            prev = f
        i += 1
    for _ in range(pend):                                # copies at the very end: nothing after them
        enc.stdin.write(prev.tobytes())
    enc.stdin.close(); enc.wait(); dec.wait()
    print(f"  dedupe: {fixed} repeated frames replaced by in-betweens, {kept} kept (camera cut), {len(stray)} stray frames held, of {i}", flush=True)
    return out


if __name__ == "__main__":
    print(smooth(sys.argv[1], sys.argv[2]))
