import json, math
from shapely.geometry import LineString, Point
import evalr
L=json.load(open('layout.json')); parts,_=evalr.evaluate(L,verbose=False)
def space(pt):
    for i,p in enumerate(parts):
        if p.contains(pt):
            for l in L['labels']:
                if p.contains(Point(l['at'])): return (l['type'],l.get('unit','pub'))
            return ('UNL',i)
    return None
for d in L['doors']:
    pt=Point(d['at']); best=None
    for w in L['walls']:
        if w['thickness']==0: continue
        ls=LineString(w['path']); dist=ls.distance(pt)
        if best is None or dist<best[0]: best=(dist,w,ls)
    dist,w,ls=best
    s=ls.project(pt); a=ls.interpolate(max(0,s-0.01)); b=ls.interpolate(s+0.01)
    dx,dy=b.x-a.x,b.y-a.y; n=math.hypot(dx,dy); dx/=n; dy/=n
    off=w['thickness']/2+0.05; hw=d['width']/2
    res=[]
    for side in (1,-1):
        ss=set()
        for k in (-hw,0,hw):
            q=Point(pt.x+dx*k-dy*off*side, pt.y+dy*k+dx*off*side); ss.add(space(q))
        res.append(ss)
    ok=all(len(s)==1 and None not in s for s in res) and res[0]!=res[1]
    print('OK ' if ok else 'BAD', d['kind'], d['at'], round(dist,3), res)
