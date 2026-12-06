import json,math
from shapely.geometry import Polygon
d=json.load(open('/home/agent/work/input.json'))
A=math.atan2(2.5,5.49)
def rot(p,a=-A):
    c,s=math.cos(a),math.sin(a); return (p[0]*c-p[1]*s,p[0]*s+p[1]*c)
def unrot(p): return rot(p,A)
def poly(pg):
    if isinstance(pg,dict): return Polygon([rot(p) for p in pg['exterior']],[[rot(p) for p in h] for h in pg['holes']])
    return Polygon([rot(p) for p in pg])
outline=Polygon([rot(p) for p in d['outline']])
cores=[(c['type'],poly(c['polygon'])) for c in d['cores']]
