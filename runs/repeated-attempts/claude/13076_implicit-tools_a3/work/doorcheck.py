import json, math
from geo import d
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
o=json.load(open('layout.json'))
P=Polygon(d['outline']); F=o['facade']; inner=P.buffer(-F,join_style=2)
C=unary_union([Polygon(c['polygon']) for c in d['cores']])
wp=[LineString(w['path']).buffer(max(w['thickness'],0.001)/2,cap_style=2,join_style=2) for w in o['walls']]
free=inner.difference(unary_union(wp)).difference(C)
geoms=list(free.geoms)
lab={}
for lb in o['labels']:
    for i,g in enumerate(geoms):
        if g.contains(Point(lb['at'])): lab[i]=f"{lb['type']}/{lb.get('unit')}"
def where(p):
    for i,g in enumerate(geoms):
        if g.contains(p): return lab.get(i,'?')
    return 'WALL'
for dr in o['doors']:
    p=Point(dr['at']); best=None
    for w in o['walls']:
        pts=w['path']
        for a,b in zip(pts,pts[1:]):
            s=LineString([a,b]); dist=s.distance(p)
            if best is None or dist<best[0]: best=(dist,a,b,w['thickness'])
    dist,a,b,t=best
    L=math.dist(a,b); tx,ty=(b[0]-a[0])/L,(b[1]-a[1])/L; nx,ny=-ty,tx
    res=[]
    for k in (-0.45,0,0.45):
        off=k*dr['width']/0.9*0.9* (dr['width']/2)/0.45 if False else k*dr['width']/0.9*0.9
        q=(dr['at'][0]+tx*k*dr['width']/0.9*0.9*(1/1), dr['at'][1]+ty*k*dr['width']/0.9)
        s1=where(Point(q[0]+nx*(t/2+0.05),q[1]+ny*(t/2+0.05))); s2=where(Point(q[0]-nx*(t/2+0.05),q[1]-ny*(t/2+0.05)))
        res.append((s1,s2))
    print(dr['kind'],dr['at'],round(dist,3),res[1], 'OK' if len(set(res))==1 else res)
