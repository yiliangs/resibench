import math, json
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import polygonize, unary_union
from shapely import affinity

s = math.sqrt(73); C, S = 8/s, 3/s
def to_local(p):
    x,y=p; return ((C*x+S*y), (-S*x+C*y))
def to_global(p):
    u,v=p; return (round(C*u - S*v,2), round(S*u + C*v,2))

outline=[[2.94,14.13],[1.57,13.61],[0.6,16.2],[1.97,16.72],[0.42,20.83],[0.16,20.73],[0.0,21.16],[6.18,23.47],[10.81,25.21],[10.97,24.79],[10.62,24.65],[12.16,20.55],[13.53,21.06],[14.5,18.47],[13.13,17.96],[13.67,16.51],[14.89,13.26],[14.93,13.28],[15.23,12.48],[15.77,11.03],[17.12,11.54],[18.07,9.0],[16.72,8.5],[18.29,4.31],[18.3,4.31],[18.44,3.94],[12.63,1.76],[7.93,0.0],[7.79,0.38],[8.07,0.48],[6.57,4.49],[6.53,4.59],[5.16,4.07],[4.19,6.67],[5.54,7.18],[4.52,9.9]]
core=[[9.35,13.01],[8.94,14.11],[10.4,14.66],[10.51,14.38],[13.65,15.55],[14.54,13.19],[11.4,12.01],[11.53,11.66],[10.09,11.12],[9.64,12.31],[9.53,12.27],[9.53,12.29],[9.26,12.19],[9.01,12.87],[9.2,12.94],[9.2,12.95]]
OL=Polygon([to_local(p) for p in outline])
CO=Polygon([to_local(p) for p in core])
FAC=0.3

def measure(walls, labels, core_t=0.15):
    # walls: list of (path_local, thickness)
    usable = OL.buffer(-FAC, join_style=2)
    bands=[CO.buffer(core_t/2, join_style=2)]
    for path,t in walls:
        bands.append(LineString(path).buffer(max(t,0.001)/2, cap_style=2, join_style=2))
    cut = unary_union(bands)
    faces = usable.difference(cut)
    polys=[]
    if faces.geom_type=='Polygon': polys=[faces]
    else: polys=[g for g in faces.geoms if g.geom_type=='Polygon']
    res={}
    assigned=[]
    for lab in labels:
        pt=Point(lab['at'])
        hit=None
        for g in polys:
            if g.contains(pt):
                hit=g; break
        if hit is None:
            assigned.append((lab,None,0)); continue
        assigned.append((lab,hit,hit.area))
        u=lab.get('unit')
        res.setdefault(u,{})
        res[u][lab['type']]=res[u].get(lab['type'],0)+hit.area
    return res, assigned, polys

def unit_total(res,u):
    return sum(v for k,v in res.get(u,{}).items())
