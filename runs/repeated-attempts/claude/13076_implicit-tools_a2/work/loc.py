from geo import *
from shapely.geometry import Polygon
from shapely.ops import unary_union
def L(p): u,v=tl(p); return (round(u+16.75,2),v)
out=Polygon([L(p) for p in d['outline']])
#print(out.length, out.area)
#print([L(p) for p in d['outline']])
