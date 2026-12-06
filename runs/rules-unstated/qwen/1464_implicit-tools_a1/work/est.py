import json, math
from shapely.geometry import Polygon, box
from shapely.ops import unary_union, split
from shapely import affinity

INPUT = json.load(open('/home/agent/work/input.json'))
p0=(0.34,7.0); p1=(29.23,61.33)
dx,dy=p1[0]-p0[0],p1[1]-p0[1]; L=math.hypot(dx,dy)
u=(dx/L,dy/L); v=(u[1],-u[0]); O=p0
def tl(p):
    x,y=p[0]-O[0],p[1]-O[1]; return (x*u[0]+y*u[1], x*v[0]+y*v[1])
def tg(s,t):
    return (O[0]+s*u[0]+t*v[0], O[1]+s*u[1]+t*v[1])

ol=[tl(p) for p in INPUT['outline']]
poly=Polygon(ol)
FAC=0.3
inner=poly.buffer(-FAC)
cores=[Polygon([tl(p) for p in c['polygon']]) for c in INPUT['cores']]
coreU=unary_union(cores)
usable=inner.difference(coreU)
print("inner area", inner.area, "usable(no cores)", usable.area)

# stair s-edges
segs={'unit0':(-2,8.30),'unit1':(10.82,20.0),'unit2':(20.0,29.18),
      'unit3':(31.68,40.86),'unit5':(40.86,50.04),'unit4':(52.53,63)}
for name,(a,b) in segs.items():
    reg=usable.intersection(box(a,-1,b,14))
    print(name, "gross usable %.2f"%reg.area)
