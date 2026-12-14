import json,sys,subprocess,numpy as np
sys.path.insert(0,'/tmp/claude-0/v2/mypip')
from edges2 import env
def strip(t,side):
    e=env(t-0.4,t+0.4); fl=np.percentile(env(t-1.5,t+1.5),10)
    s=''.join('.' if v<=fl+5 else '-' if v<=fl+12 else '#' for v in e[::2])
    k=len(s)//2; return s[:k]+'|'+s[k:]
E=json.load(open(sys.argv[1])); keys=sys.argv[2:] or list(E)
for k in keys:
    print('==',k)
    for a,b in E[k]:
        print(f'  start {a:8.3f} {strip(a,0)}   end {b:8.3f} {strip(b,1)}')
