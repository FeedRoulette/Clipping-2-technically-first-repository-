import sys,subprocess,numpy as np
a,b=float(sys.argv[1]),float(sys.argv[2])
raw=subprocess.run(["ffmpeg","-v","error","-ss",str(a),"-to",str(b),"-i","/tmp/claude-0/v2/mypip/src/pitch.mp4","-ac","1","-ar","16000","-f","s16le","-"],capture_output=True).stdout
x=np.frombuffer(raw,np.int16).astype(float)
print(f"== {a}-{b}")
print(" ".join(f"{a+i/16000:.2f}:{int(20*np.log10(np.sqrt((x[i:i+480]**2).mean())+1))}" for i in range(0,len(x)-480,480)))
