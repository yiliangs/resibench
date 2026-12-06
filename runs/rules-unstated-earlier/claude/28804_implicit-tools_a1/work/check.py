import json
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, split
d=json.load(open('layout.json'))
O=[[0.17, 5.82], [0.0, 5.88], [3.11, 14.27], [3.94, 16.52], [4.04, 16.48], [4.05, 16.51], [11.03, 13.92], [12.54, 13.36], [12.66, 13.7], [12.73, 13.88], [13.02, 14.65], [13.17, 15.08], [13.18, 15.08], [13.26, 15.3], [22.28, 11.96], [22.61, 11.84], [18.76, 1.46], [18.75, 1.46], [18.66, 1.21], [18.65, 1.19], [16.83, 1.86], [16.34, 2.04], [15.58, 0.0], [14.63, 0.35], [13.13, 0.91], [13.42, 1.71], [9.3, 3.24], [8.69, 1.6], [8.58, 1.28], [7.26, 1.77], [4.42, 2.82], [4.15, 2.92], [3.86, 2.13], [1.4, 3.04], [1.92, 4.44], [2.16, 5.08]]
C=Polygon([[9.49, 11.79], [11.79, 10.93], [10.22, 6.68], [7.91, 7.54]])
outl=Polygon(O); inner=outl.buffer(-d['facade'],join_style=2)
W=d['walls']
wb=unary_union([LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2) for w in W if w['thickness']>0])
free=inner.difference(wb).difference(C)
pieces=list(getattr(free,'geoms',[free]))
for w in W:
    if w['thickness']==0:
        ln=LineString(w['path']); pieces=[q for g in pieces for q in split(g,ln).geoms]
names=[]
for g in pieces:
    ls=[l for l in d['labels'] if g.contains(Point(l['at']))]
    nm=(ls[0]['type']+str(ls[0].get('unit','P'))) if ls else None
    names.append(nm)
    if g.area>0.05 and not ls: print("unlabeled",round(g.area,2))
for l in d['labels']:
    if not any(g.contains(Point(l['at'])) for g in pieces): print("label not in space",l)
def space(p):
    for g,n in zip(pieces,names):
        if g.buffer(0.001).contains(Point(p)): return n
    if C.contains(Point(p)): return "CORE"
    return None
import math
for dr in d['doors']:
    p=dr['at']; best=None
    for w in W:
        pa=w['path']
        for a,b in zip(pa,pa[1:]):
            ls=LineString([a,b])
            if ls.distance(Point(p))<0.03 and w['thickness']>0: best=(a,b,w['thickness'])
    if not best: print("door not on wall",dr); continue
    a,b,t=best; L=math.dist(a,b); ux,uy=(b[0]-a[0])/L,(b[1]-a[1])/L; nx,ny=-uy,ux
    res=[]
    for s in (-1,0,1):
        q=(p[0]+ux*s*dr['width']/2*0.98,p[1]+uy*s*dr['width']/2*0.98)
        res.append((space((q[0]+nx*(t/2+0.05),q[1]+ny*(t/2+0.05))),space((q[0]-nx*(t/2+0.05),q[1]-ny*(t/2+0.05)))))
    print(dr['kind'],res[1], "OK" if len(set(res))==1 else res)
