import json, math
from shapely.geometry import Polygon
d=json.load(open('input.json'))
A=math.radians(125.14)
c,s=math.cos(A),math.sin(A)
O=(36.99,0.0)
def fwd(p):
    x,y=p[0]-O[0],p[1]-O[1]
    return (round(x*c+y*s,3), round(-x*s+y*c,3))
def inv(p):
    X,Y=p
    return (O[0]+X*c-Y*s, O[1]+X*s+Y*c)
def poly(p):
    if isinstance(p,dict): return Polygon([fwd(q) for q in p['exterior']],[[fwd(q) for q in h] for h in p['holes']])
    return Polygon([fwd(q) for q in p])
outline=Polygon([fwd(p) for p in d['outline']])
cores=[(cc['type'],poly(cc['polygon'])) for cc in d['cores']]
