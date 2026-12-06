import json, numpy as np
from geo import *
from shapely.ops import unary_union
o=json.load(open('layout.json'))
G=Polygon(d['outline']); f=o['facade']
band=G.difference(G.buffer(-f,join_style=2))
WU=unary_union([LineString(w['path']).buffer(max(w['thickness'],0.001)/2,cap_style=2,join_style=2) for w in o['walls']])
cores=[(c['type'],Polygon(c['polygon'])) for c in d['cores']]
free=G.difference(band).difference(WU).difference(unary_union([p for t,p in cores]))
polys=list(free.geoms)
def what(pt):
    for t,p in cores:
        if p.buffer(0.03).contains(pt): return t
    for pg in polys:
        if pg.contains(pt):
            ls=[l for l in o['labels'] if pg.contains(Point(l['at']))]
            return (ls[0]['type'],ls[0].get('unit')) if ls else '?'
    return 'wall'
for dd in o['doors']:
    p=Point(dd['at']); best=None
    for w in o['walls']:
        pts=w['path']
        for a,b in zip(pts,pts[1:]):
            ls=LineString([a,b]); dist=ls.distance(p)
            if best is None or dist<best[0]: best=(dist,a,b,w['thickness'])
    dist,a,b,t=best
    v=np.array(b)-np.array(a); v=v/np.linalg.norm(v); n=np.array([-v[1],v[0]])
    sides=[]
    for sgn in (1,-1):
        s=set()
        for k in np.linspace(-dd['width']/2,dd['width']/2,7):
            q=np.array(dd['at'])+v*k+n*sgn*(t/2+0.06)
            s.add(str(what(Point(q))))
        sides.append(s)
    ok=all(len(s)==1 and 'wall' not in s and "?" not in s for s in sides)
    if not ok or dist>0.02: print('BAD',dd,round(dist,3),sides)
    else: print('ok',dd['kind'],sides)
