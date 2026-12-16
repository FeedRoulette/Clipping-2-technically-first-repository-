import json,sys
C=json.load(open('work/cams.json'))
W=[(a,b) for a,b,f in C if f and min(s for x,s in f)<0.15 and b-a>1]
for n in sys.argv[1:]:
    E=json.load(open(n if n.endswith('.json') else f'new/{n}.json')); c=0; fx=[]; tot=0
    for a,b in E:
        for wa,wb in W:
            s,e=max(a,wa),min(b,wb)
            if e-s>0.15: fx.append([round((c+s-a)/1.1,2),-1]); tot+=(e-s)/1.1; print(n,'wide',round(s,2),round(e,2),'-> out',round((c+s-a)/1.1,2),round((c+e-a)/1.1,2))
        c+=b-a
    print(n,'FORCE',json.dumps(fx),'host',round(tot,1),'dur',round(c/1.1,1))
