import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from geo import outline, cores
L=json.load(open('layout.json'))
O=Polygon(outline)
band=O.difference(O.buffer(-L['facade'],join_style=2))
ws=[(LineString(w['path']),w['thickness']) for w in L['walls']]
allw=unary_union([l.buffer(max(t,0.002)/2,cap_style=2,join_style=2) for l,t in ws])
cs=[Polygon(c['polygon']) for c in cores]
free=O.difference(unary_union([band,allw]+cs))
polys=list(free.geoms)
lab={}
for lb in L['labels']:
    for i,g in enumerate(polys):
        if g.contains(Point(lb['at'])): lab[i]=(lb['type'],lb.get('unit'))
def space(pt):
    for i,g in enumerate(polys):
        if g.contains(Point(pt)): return lab.get(i,('?',None))
    for c in cs:
        if c.contains(Point(pt)): return ('CORE',None)
    return ('wall/none',None)
for d in L['doors']:
    p=Point(d['at'])
    best=min(ws,key=lambda w:w[0].distance(p))
    l,t=best
    s=l.project(p); a=l.interpolate(max(s-0.01,0)); b=l.interpolate(min(s+0.01,l.length))
    dx,dy=b.x-a.x,b.y-a.y; n=math.hypot(dx,dy); dx/=n; dy/=n
    nx,ny=-dy,dx; off=t/2+0.05
    res=[]
    for e in (-d['width']/2+0.02,0,d['width']/2-0.02):
        cx,cy=p.x+dx*e,p.y+dy*e
        res.append((space((cx+nx*off,cy+ny*off)),space((cx-nx*off,cy-ny*off))))
    ok=all(r==res[1] for r in res)
    print(d['kind'],d['at'],res[1],'' if ok else 'SPAN-PROBLEM',res)
