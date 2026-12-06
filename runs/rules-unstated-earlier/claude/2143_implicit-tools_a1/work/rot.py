from inp import D
import math
from shapely.geometry import Polygon
th=math.atan2(8.84,10.73)
c,s=math.cos(th),math.sin(th)
def to_l(p): x,y=p; return (round(x*c+y*s,2), round(-x*s+y*c,2))
def to_g(p): u,v=p; return (round(u*c-v*s,2), round(u*s+v*c,2))
