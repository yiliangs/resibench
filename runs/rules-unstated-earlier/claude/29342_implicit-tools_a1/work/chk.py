import json, numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
exec(open('geo.py').read().split("ang=")[0])
d=json.load(open('layout.json'))
P=Polygon(O);C=Polygon(ext,[hole])
sol=[C]+[LineString(w['path']).buffer(max(w['thickness'],0.004)/2,cap_style=2,join_style=2) for w in d['walls']]
free=P.buffer(-d['facade'],join_style=2).difference(unary_union(sol))
parts=list(free.geoms)
def name(pt):
    for l in d['labels']:
        for g in parts:
            if g.contains(Point(l['at'])) and g.contains(Point(pt)): return f"{l['type']}{l.get('unit','')}"
    return None
for dr in d['doors']:
    p=np.array(dr['at']); best=None
    for w in d['walls']:
        pts=w['path']
        for a,b in zip(pts,pts[1:]):
            a,b=np.array(a),np.array(b); dist=LineString([a,b]).distance(Point(p))
            if best is None or dist<best[0]: best=(dist,a,b,w['thickness'])
    _,a,b,t=best; dv=(b-a)/np.linalg.norm(b-a); n=np.array([-dv[1],dv[0]]); off=t/2+0.05
    res=[]
    for s in (-1,1):
        res.append([name(p+s*n*off+e*dv*dr['width']/2*0.98) for e in (-1,0,1)])
    print(dr['kind'],res)
