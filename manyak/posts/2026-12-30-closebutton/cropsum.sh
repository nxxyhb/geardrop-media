node facecheck.js ${1:-scene.html} 2>&1 | python3 -c "
import sys,json
from collections import defaultdict
d=defaultdict(list); ov=[]
for l in sys.stdin:
    if l.startswith('OVERLAP'): ov.append(l.split()[1]+' '+l.split()[2]); continue
    if not l.startswith('CROP'): print(l.strip()); continue
    p=l.split(' ',2); t=float(p[1]); j=json.loads(p[2]); d[j['who']].append((t,j['x'],j['R']))
print('overlaps:',' '.join(ov))
for w,v in d.items():
    g=[];cur=[v[0]]
    for a in v[1:]:
        if a[0]-cur[-1][0]<0.15: cur.append(a)
        else: g.append(cur);cur=[a]
    g.append(cur)
    for c in g: print(w,c[0][0],c[-1][0],'x',c[0][1],'R',c[0][2], '| last x',c[-1][1])
"
