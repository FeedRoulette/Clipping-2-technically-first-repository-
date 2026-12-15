"""tscheck.py CLIP.mp4 [...] -- YouTube Shorts export gate (Dec 15). Run on EVERY clip before delivery.

PASS needs all of:
  - audio frame timestamps step by exactly nb_samples (the Raw Law / MyPip "smooshed opening" bug stamped
    ~118 frames 1 sample apart over the first ~2.5 s; packet-level dts checks did NOT catch it)
  - a clean decode (`ffmpeg -v warning -f null` prints nothing)
  - first video frame is a keyframe (I) and video + audio start at 0
  - export flags: h264 yuv420p, aac 48000 Hz
"""
import json, subprocess, sys


def run(*a):
    return subprocess.run(list(a), capture_output=True, text=True)


def check(f):
    probs = []
    fr = run("ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "frame=pts,nb_samples",
             "-of", "csv=p=0", f).stdout.split()
    d = [[int(x) for x in l.split(",")[:2]] for l in fr if l.strip(",")]
    bad = [i for i in range(1, len(d)) if d[i][0] - d[i - 1][0] != d[i - 1][1]]
    if bad:
        probs.append(f"{len(bad)} bad audio frame timestamps (first at {d[bad[0]][0] / 48000:.2f}s)")
    warn = run("ffmpeg", "-v", "warning", "-i", f, "-f", "null", "-").stderr.strip()
    if warn:
        probs.append(f"decode warnings: {warn.splitlines()[0][:100]}")
    k = run("ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "frame=pict_type",
            "-read_intervals", "%+#1", "-of", "csv=p=0", f).stdout.strip().strip(",")
    if k != "I":
        probs.append(f"first video frame is {k!r}, not I")
    st = json.loads(run("ffprobe", "-v", "error", "-show_entries",
                        "stream=codec_type,codec_name,pix_fmt,sample_rate,start_time", "-of", "json", f).stdout)["streams"]
    for s in st:
        if abs(float(s.get("start_time", 0))) > 0.001:
            probs.append(f"{s['codec_type']} starts at {s['start_time']}")
        if s["codec_type"] == "video" and (s["codec_name"] != "h264" or s.get("pix_fmt") != "yuv420p"):
            probs.append(f"video {s['codec_name']}/{s.get('pix_fmt')}")
        if s["codec_type"] == "audio" and (s["codec_name"] != "aac" or s.get("sample_rate") != "48000"):
            probs.append(f"audio {s['codec_name']}/{s.get('sample_rate')}")
    print(("PASS " if not probs else "FAIL ") + f + ("" if not probs else "\n  - " + "\n  - ".join(probs)))
    return not probs


if __name__ == "__main__":
    ok = all([check(f) for f in sys.argv[1:]])
    sys.exit(0 if ok else 1)
