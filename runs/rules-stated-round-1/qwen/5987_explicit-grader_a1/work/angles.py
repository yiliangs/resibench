import json, math
import numpy as np
from shapely.geometry import Polygon, Point
from check import convert, load, O, D, report

pts=D['outline']
angs=[];Lens=[]
for a,b in zip(pts, pts[1:]+pts[:1]):
    L=math.hypot(b[0]-a[0],b[1]-a[1]); ang=math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))%90
    angs.append(ang);Lens.append(L)
angs=np.array(angs);Lens=np.array(Lens)
# circular mean period 90
z=(Lens*np.exp(1j*np.radians(angs*4))).sum()
print('circ mean mod90', (np.degrees(np.angle(z))/4)%90)
# best window +-5
best=None
for th in np.arange(0,90,0.01):
    d=np.abs((angs-th+45)%90-45)
    s=Lens[d<=5].sum()
    if best is None or s>best[0]: best=(s,th)
print('best 5deg window', best, 'total', Lens.sum())
# weighted mean of that window
th=best[1]; d=np.abs((angs-th+45)%90-45); m=d<=5
print('window mean', (Lens[m]*angs[m]).sum()/Lens[m].sum(), 'share', Lens[m].sum()/Lens.sum())

L=load(); C=convert(L)
spaces=C['spaces']
labels=L['labels']
tot=0; byang={}
facade_edges=0
inner=O.buffer(-L['facade'], join_style=2)
for s in spaces:
    cs=list(s.exterior.coords)
    for a,b in zip(cs[:-1],cs[1:]):
        ln=math.hypot(b[0]-a[0],b[1]-a[1])
        if ln<=0.5: continue
        ang=math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))%90
        tot+=ln
        k=round(ang,1)
        byang[k]=byang.get(k,0)+ln
print('total room edge >0.5m', round(tot,1))
for k,v in sorted(byang.items(), key=lambda kv:-kv[1])[:18]:
    print(f'  ang {k:5.1f} len {v:7.1f}  {100*v/tot:5.1f}%')
for cand in (23.0,23.3,23.5,23.6,23.8,24.0):
    ok=sum(v for k,v in byang.items() if abs((k-cand+45)%90-45)<=2)
    print('cand',cand,'share',round(ok/tot,3))
