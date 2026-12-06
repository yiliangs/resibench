import json
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
p0 = np.array([9.11,43.15]); p1 = np.array([45.94,9.61])
d = (p1-p0)/np.linalg.norm(p1-p0); n = np.array([-d[1], d[0]])
def to_uv(p):
    v=np.array(p)-p0; return (float(v@d), float(v@n))
def from_uv(u,v):
    q=p0+u*d+v*n; return (float(q[0]),float(q[1]))
outline=Polygon(data['outline'])

# sample facade: for given u, cast line v=-15..2, find boundary crossings
def facade_v(u):
    a=from_uv(u,-15); b=from_uv(u,2.0)
    line=LineString([a,b])
    inter=line.intersection(outline.boundary)
    vs=[]
    if inter.is_empty: return None,None
    geoms = inter.geoms if hasattr(inter,'geoms') else [inter]
    for g in geoms:
        if g.geom_type=='Point':
            vs.append(to_uv((g.x,g.y))[1])
        elif g.geom_type=='LineString':
            for c in g.coords: vs.append(to_uv(c)[1])
    if not vs: return None,None
    return max(vs), min(vs)

if __name__=='__main__':
    for u in [0.2,2,5,8,10.4,12,15.6,18,22,24.5,24.7,26,30,34.8,36,39.4,40.9,44,47,49.5]:
        vn,vs=facade_v(u)
        print(u, None if vn is None else round(vn,2), None if vs is None else round(vs,2))
