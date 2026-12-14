import subprocess,sys,numpy as np
src,a,b=sys.argv[1],float(sys.argv[2]),float(sys.argv[3])
raw=subprocess.run(["ffmpeg","-v","error","-ss",f"{a:.3f}","-to",f"{b:.3f}","-i",src,"-ac","1","-ar","16000","-f","s16le","-"],capture_output=True).stdout
x=np.frombuffer(raw,np.int16).astype(np.float32); n=480
print(f"{a:.2f}-{b:.2f}:"," ".join(f"{a+i/16000:.2f}:{20*np.log10(np.sqrt((x[i:i+n]**2).mean())+1):.0f}" for i in range(0,len(x)-n,n)))
