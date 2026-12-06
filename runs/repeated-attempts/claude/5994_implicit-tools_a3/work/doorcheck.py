import json,sys,math
from shapely.geometry import LineString, Point
from check import build
L=json.load(open(sys.argv[1]))
o,inner,walls,cores,polys=build(L)
labs={}
for lb in L['labels']:
    for j,p in enumerate(polys):
        if p.contains(Point(lb['at'])): labs[j]=lb
def sp(pt):
    for j,p in enumerate(polys):
        if p.contains(Point(pt)): return j
    return None
for d in L['doors']:
    pt=Point(d['at']); best=None
    for w in L['walls']:
        if w['thickness']==0: continue
        ls=LineString(w['path'])
        if ls.distance(pt)<=w['thickness']/2+1e-6:
            # segment direction
            cs=w['path']
            for a,b in zip(cs[:-1],cs[1:]):
                seg=LineString([a,b])
                if seg.distance(pt)<=w['thickness']/2+1e-6:
                    best=(a,b,w['thickness'])
    if not best: print('NO WALL',d); continue
    a,b,t=best; dx=b[0]-a[0];dy=b[1]-a[1];n=math.hypot(dx,dy);ux,uy=dx/n,dy/n;nx,ny=-uy,ux
    res=set()
    for k in (-0.5,-0.25,0,0.25,0.5):
        s=k*(d['width']-0.02)
        cx=d['at'][0]+ux*s;cy=d['at'][1]+uy*s
        p1=sp((cx+nx*(t/2+0.06),cy+ny*(t/2+0.06)));p2=sp((cx-nx*(t/2+0.06),cy-ny*(t/2+0.06)))
        res.add((p1,p2))
    ok=len(res)==1 and None not in list(res)[0]
    if not ok:
        print('BAD',d['at'],d['kind'],[(labs.get(p1,{}).get('type') if p1 is not None else None,labs.get(p2,{}).get('type') if p2 is not None else None) for p1,p2 in res])
print('door check done')
