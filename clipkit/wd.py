import json,sys
w=json.load(open(sys.argv[1]));w=w['words'] if isinstance(w,dict) else w
a,b=float(sys.argv[2]),float(sys.argv[3])
print(' '.join(f"{x.get('start',x.get('s')):.2f}{x.get('word',x.get('w')).strip()}" for x in w if a<=x.get('start',x.get('s'))<=b))
