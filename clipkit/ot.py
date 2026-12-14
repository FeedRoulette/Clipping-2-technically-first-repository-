import json,sys
e=json.load(open(sys.argv[1])); c=0; cum=[]
for a,b in e: cum.append(c); c+=b-a
for ts in map(float,sys.argv[2:]):
    for (a,b),k in zip(e,cum):
        if a-0.01<=ts<=b+0.01: print(ts, round((k+ts-a)/1.1,2)); break
    else: print(ts,'NOT IN PIECE')
print('total', round(c/1.1,2))
