import json, math
from shapely.geometry import Polygon, box, LineString, Point
from shapely.ops import unary_union
from geom import to_local, DATA
import build as B

slab=Polygon([to_local(p) for p in DATA['outline']])
facade_band=slab.difference(slab.buffer(-B.FAC))
wb=[facade_band]+[LineString(pts).buffer(t/2,cap_style=2) for pts,t in B.walls if t>0]
wband=unary_union(wb)
cores=[Polygon([to_local(p) for p in (c['polygon'] if isinstance(c['polygon'],list) else c['polygon']['exterior'])]) for c in DATA['cores']]
outline_edge=slab.boundary
def netpoly(poly):
    p=poly.difference(wband)
    for cp in cores: p=p.difference(cp)
    if p.geom_type=='MultiPolygon': p=max(p.geoms,key=lambda g:g.area)
    return p
def mre(p):
    r=p.minimum_rotated_rectangle; xs=list(r.exterior.coords)
    e1=math.dist(xs[0],xs[1]); e2=math.dist(xs[1],xs[2]); return min(e1,e2),max(e1,e2)

from collections import defaultdict
beds=defaultdict(list); livs=defaultdict(list); corr=defaultdict(float); net=defaultdict(float)
print("=== flags ===")
for u,t,poly,lab in B.rooms:
    p=netpoly(poly); w,l=mre(p)
    fac=p.boundary.intersection(outline_edge.buffer(B.FAC+0.06)).length
    fill=p.area/(w*l); flag=""
    if t=='living':
        if p.area<10:flag+=" SIZE"
        if w<3.23:flag+=" W<3.23"
        if l/w>2.05:flag+=" ARCHPROP"
        if fill<0.75:flag+=" FILL"
        if fac<1 or fac*1.4<p.area/10:flag+=" FAC"
        livs[u].append(p.area)
    if t=='bedroom':
        if p.area<10:flag+=" SIZE"
        if w<2.36:flag+=" W"
        if w/l<0.48:flag+=" PROP"
        if fill<0.75:flag+=" FILL"
        if fac<1 or fac*1.4<p.area/10:flag+=" FAC"
        beds[u].append((p.area,w))
    if t=='bathroom':
        if w<1.7:flag+=" BW"
        if p.area<3.8:flag+=" BA"
    if t=='corridor':
        corr[u]+=p.area
        if fac>=0.3:flag+=" CORRFAC"
    if t!='balcony':net[u]+=p.area
    if flag:print(f"u{u} {t:9s} A={p.area:5.2f} w={w:.2f} l={l:.2f} fac={fac:.2f}{flag}")
print("=== summary ===")
for u in sorted(net):
    mb=max(beds[u])[0] if beds[u] else 0; ml=max(livs[u]) if livs[u] else 0
    fb=max(beds[u]) if beds[u] else (0,0)
    print(f"u{u} net={net[u]:.1f} firstbed={fb[0]:.1f}/w{fb[1]:.2f} maxliv={ml:.1f} ratio={ml/mb if mb else 0:.2f} corr%={100*corr[u]/net[u]:.1f}")
