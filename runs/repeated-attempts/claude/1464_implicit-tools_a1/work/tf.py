import json, math
from shapely.geometry import Polygon
d=json.load(open('inp.json'))
th=math.atan2(2.18,1.15)
c,s=math.cos(th),math.sin(th)
def to_l(p): x,y=p; return (round(x*c+y*s,2), round(-x*s+y*c,2))
def to_g(p): u,v=p; return (u*c - v*s, u*s+v*c)
