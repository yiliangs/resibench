import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
d=json.load(open('in.json')); o=json.load(open('layout.json'))
out=Polygon(d['outline']); inner=out.buffer(-o['facade'],join_style=2)
wb=[LineString(w['path']).buffer(max(w['thickness'],0.002)/2,cap_style=2,join_style=2) for w in o['walls']]
free=inner.difference(unary_union(wb)).difference(unary_union([Polygon(k['polygon']) for k in d['cores']]))
comps=list(free.geoms)
lab={}
for L in o['labels']:
    for i,c in enumerate(comps):
        if c.contains(Point(L['at'])): lab[i]=(L['type'],L.get('unit'))
class _G:
    def add_edge(s,a,b): pass
G=_G()

for dr in o['doors']:
    p=Point(dr['at'])
    # find wall segment containing door
    best=None
    for w in o['walls']:
        pts=w['path']
        for a,b in zip(pts,pts[1:]):
            ls=LineString([a,b]); dd=ls.distance(p)
            if best is None or dd<best[0]: best=(dd,a,b,w['thickness'])
    dd,a,b,t=best
    vx,vy=b[0]-a[0],b[1]-a[1]; n=math.hypot(vx,vy); nx_,ny_=-vy/n,vx/n
    off=t/2+0.15
    sides=[]
    for s in (1,-1):
        q=Point(p.x+s*nx_*off,p.y+s*ny_*off)
        hit=[i for i,c in enumerate(comps) if c.contains(q)]
        sides.append(lab.get(hit[0],'?') if hit else 'none')
    # width check: clear span along wall on each side
    ok=True
    for s in (1,-1):
        for e in (-1,1):
            q=Point(p.x+s*nx_*off+e*vx/n*dr['width']/2*0.98, p.y+s*ny_*off+e*vy/n*dr['width']/2*0.98)
            if not free.contains(q): ok=False
    print(dr['kind'],dr['at'],round(dd,3),sides,'' if ok else 'WIDTH-CLASH')
    if 'none' not in sides and '?' not in sides: G.add_edge(sides[0],sides[1])
