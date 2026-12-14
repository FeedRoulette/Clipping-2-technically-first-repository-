import subprocess,sys,numpy as np
src=sys.argv[1]
for t in map(float,sys.argv[2:]):
    a=t-0.15
    raw=subprocess.run(["ffmpeg","-v","error","-ss",f"{a:.3f}","-t","0.3","-i",src,"-ac","1","-ar","16000","-f","s16le","-"],capture_output=True).stdout
    x=np.frombuffer(raw,np.int16).astype(np.float32); n=320; h=160
    e=[(a+i/16000+0.01,20*np.log10(np.sqrt((x[i:i+n]**2).mean())+1)) for i in range(0,len(x)-n,h)]
    m=min(e,key=lambda z:z[1])
    print(f"{t:.2f}: min {m[1]:.0f}@{m[0]:.2f}  ", " ".join(f"{v:.0f}" for _,v in e))
