import json,math
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
exec(open('inp.py').read())
A=math.atan2(0.98,16.19)
def rot(p,ang):
    c,s=math.cos(ang),math.sin(ang); return (p[0]*c-p[1]*s,p[0]*s+p[1]*c)
OUT=Polygon(D["outline"])
CORES=[(k["type"],Polygon(k["polygon"])) for k in D["cores"]]
