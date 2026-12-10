"""Join section mp4s + their words.json into one source: python3 combine_sections.py OUT A B ... (prints offsets)."""
import sys,json,subprocess
out=sys.argv[1];parts=sys.argv[2:]
off=0;W=[];L=open(f'{out}_list.txt','w');offs={}
for p in parts:
    d=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f'{p}.mp4']))
    offs[p]=off
    for x in json.load(open(f'{p}.words.json')): W.append(dict(x,s=round(x['s']+off,3),e=round(x['e']+off,3)))
    L.write(f"file '{p}.mp4'\n");off+=d
L.close()
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',f'{out}_list.txt','-map','0:v','-map','0:a','-c','copy',f'{out}.mp4'],check=True)
json.dump(W,open(f'{out}.words.json','w'));print(offs, off)
