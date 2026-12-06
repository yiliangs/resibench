import json
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
exec(open('geo.py').read().split('th=')[0])
o=json.load(open('layout.json'))
O=Polygon(d["outline"]); C=Polygon(d["core"]); inner=O.buffer(-0.3,join_style=2)
ws=[(LineString(w["path"]),w["thickness"]) for w in o["walls"]]
wg=unary_union([l.buffer(max(t,0.002)/2,cap_style=2,join_style=2) for l,t in ws])
polys=list(inner.difference(C).difference(wg).geoms)
def name(p):
    if C.contains(p): return "CORE"
    for lb in o["labels"]:
        for q in polys:
            if q.contains(p) and q.contains(Point(lb["at"])): return f'{lb["type"]}{lb.get("unit","")}'
    return "?"
for dr in o["doors"]:
    p=Point(dr["at"])
    l,t=min(ws,key=lambda w:w[0].distance(p))
    pr=l.project(p); a=l.interpolate(pr-0.01); b=l.interpolate(pr+0.01)
    dx,dy=b.x-a.x,b.y-a.y; n=(dx*dx+dy*dy)**.5; nx,ny=-dy/n,dx/n; k=t/2+0.08
    print(dr["kind"],name(Point(p.x+nx*k,p.y+ny*k)),"|",name(Point(p.x-nx*k,p.y-ny*k)))
