"""Download only the source-quality video segments of a Twitch VOD covering [START, END] seconds.
usage (in the work dir holding m3u8_url.txt = audio_only playlist URL, segdur.txt = "NAME DUR" per segment):
  python3 twitch_fetch_section.py NAME START END   -> NAME.mp4 + hd/NAME.json {t0}.  Drop "-muted" segments if concat fails."""
import sys,subprocess,os,json
base=open('./m3u8_url.txt').read().strip().rsplit('/',2)[0]+'/chunked/'
segs=[l.split() for l in open('./segdur.txt')]
name,a,b=sys.argv[1],float(sys.argv[2]),float(sys.argv[3])
t=0;sel=[];t0=None
for n,d in segs:
    d=float(d)
    if t+d>a and t<b:
        sel.append(n); t0=t if t0 is None else t0
    t+=d
dd=os.path.abspath(f'./hd/{name}_ts');os.makedirs(dd,exist_ok=True)
urls='\n'.join(f'{base}{n} -o {dd}/{n}' for n in sel)
subprocess.run(f"xargs -P 16 -L1 curl -s --retry 4", input=urls,text=True,shell=True,check=True)
open(f'{dd}/list.txt','w').write(''.join(f"file '{dd}/{n}'\n" for n in sel))
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',f'{dd}/list.txt','-c','copy',f'./{name}.mp4'],check=True)
json.dump({'t0':t0},open(f'./hd/{name}.json','w'))
print(name,t0,len(sel))
