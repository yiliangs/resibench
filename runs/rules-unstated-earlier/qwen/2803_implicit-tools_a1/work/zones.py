import json, math
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union, transform
inp = json.load(open('/home/agent/work/input.json'))
outline = Polygon(inp['outline'])
cores=[]
for c in inp['cores']:
    p=c['polygon']
    poly = Polygon(p['exterior'],p['holes']) if isinstance(p,dict) else Polygon(p)
    cores.append((c['type'],poly))
th=math.radians(9.4); ct,st=math.cos(th),math.sin(th)
def rot(x,y,z=None): return (x*ct+y*st,-x*st+y*ct)
O=transform(rot,outline)
C=[(t,transform(rot,p)) for t,p in cores]
inner=O.buffer(-0.3,join_style=2)
usable=inner.difference(unary_union([p for _,p in C]))
def area(b): 
    g=usable.intersection(b); return round(g.area,2)
print('north v>=18.6 full:', area(box(0,18.6,25,25)))
print('north v>=17.5 full:', area(box(0,17.5,25,25)))
print('south v<=4.78 full:', area(box(0,-2,25,4.78)))
print('south v<=5.9 full:', area(box(0,-2,25,5.9)))
print('left strip u<=11.33 v4.78..18.6:', area(box(0,4.78,11.33,18.6)))
print('left strip u<=11.33 v-2..18.6:', area(box(0,-2,11.33,18.6)))
print('right-mid u>=11.33 v4.78..18.6:', area(box(11.33,4.78,25,18.6)))
print('south-right u>=11.33 v<=5.9:', area(box(11.33,-2,25,5.9)))
print('south-left u<=11.33 v<=5.9:', area(box(0,-2,11.33,5.9)))
print('north-left u<=11.33 v>=17.5:', area(box(0,17.5,11.33,25)))
print('north-right u>=11.33 v>=17.5:', area(box(11.33,17.5,25,25)))
print('total usable', round(usable.area,2))
