import json, numpy as np
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
from geom import D, uv, xy
from analyze import OU, CU

def vbounds(u0,u1):
    s = OU.intersection(box(u0,-10,u1,20)).difference(CU)
    xs=[p[0] for p in s.exterior.coords] if s.geom_type=='Polygon' else []
    # get min/max v over all coords
    import shapely
    coords=[]
    for g in (s.geoms if s.geom_type=='MultiPolygon' else [s]):
        coords+=list(g.exterior.coords)
    vs=[c[1] for c in coords]
    return min(vs),max(vs)

units = {
 'U_A':(0,7.46),'U_B':(10.4,16.9),'U_C':(16.9,24.65),
 'U_D':(27.61,35.7),'U_E':(35.7,42.22),'U_F':(45.9,52.6),
 'stair1slab':(7.46,10.4),'stair2slab':(24.65,27.61),'stair3slab':(42.22,45.2),
}
for k,(u0,u1) in units.items():
    lo,hi=vbounds(u0,u1)
    print(f'{k:12s} u[{u0},{u1}] v[{lo:.2f},{hi:.2f}]')
