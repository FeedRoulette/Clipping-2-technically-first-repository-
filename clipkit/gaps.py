"""gaps.py SRC A B : list quiet runs (>=60 ms below floor+12 dB) between A and B, 10 ms hop."""
import subprocess, sys, numpy as np
src, a, b = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
raw = subprocess.run(["ffmpeg","-v","error","-ss",f"{a:.3f}","-to",f"{b:.3f}","-i",src,"-ac","1","-ar","16000","-f","s16le","-"],capture_output=True).stdout
x = np.frombuffer(raw, np.int16).astype(np.float32)
e = np.array([20*np.log10(np.sqrt((x[i:i+160]**2).mean())+1) for i in range(0, len(x)-160, 160)])
q = e <= np.percentile(e, 10) + 12; runs=[]; i=0
while i < len(q):
    if q[i]:
        j=i
        while j<len(q) and q[j]: j+=1
        if j-i>=6: runs.append(f"{a+i/100:.2f}-{a+j/100:.2f}")
        i=j
    else: i+=1
print(" ".join(runs))
