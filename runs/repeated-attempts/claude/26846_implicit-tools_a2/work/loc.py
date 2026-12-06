from geo import *
from shapely.geometry import Polygon, box
def L(p): u,v=to(p); return (round(u-9.35,2), round(v+8.45,2))
def G(p): return fr((p[0]+9.35, p[1]-8.45))
OL=Polygon([L(p) for p in O]); CL=Polygon([L(p) for p in C])
inner=OL.buffer(-0.3,join_style=2)
