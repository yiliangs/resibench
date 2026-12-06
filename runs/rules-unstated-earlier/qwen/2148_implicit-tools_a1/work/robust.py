import design
from engine import ROUT, RCORES
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from shapely.validation import make_valid
from collections import defaultdict

walls, labels, doors = design.walls, design.labels, design.doors

def run(fac_join, cap, join):
    inner = ROUT.buffer(-0.3, join_style=fac_join)
    solids = [p for _, p in RCORES]
    zeros = []
    for w in walls:
        if w['thickness'] == 0: zeros.append(LineString(w['path']))
        else: solids.append(LineString(w['path']).buffer(w['thickness']/2, cap_style=cap, join_style=join))
    usable = make_valid(inner.difference(unary_union(solids)))
    for ln in zeros: usable = usable.difference(ln.buffer(1e-6))
    usable = make_valid(usable)
    polys = list(usable.geoms) if usable.geom_type=='MultiPolygon' else ([usable] if usable.geom_type=='Polygon' else [g for g in usable.geoms if g.geom_type=='Polygon'])
    units = defaultdict(float); miss=0; pub=0.0
    for lab in labels:
        pt=Point(lab['at']); hit=None
        for p in polys:
            if p.covers(pt): hit=p; break
        if hit is None: miss+=1; continue
        if lab.get('unit') is None: pub+=hit.area
        elif lab['type']!='balcony': units[lab['unit']]+=hit.area
    return units, miss, pub, len(polys)

for name, fj, cap, j in [('mitre/butt',2,2,2),('round/round',1,1,1),('round/square',1,3,1)]:
    u,m,p,n = run(fj,cap,j)
    print(name, 'miss=',m,'polys=',n,'public=%.1f'%p, {k:round(v,1) for k,v in sorted(u.items())})
