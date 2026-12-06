import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import split, unary_union
import shapely.affinity as aff

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
DEG=25.0
def toframe(g): return aff.rotate(g,-DEG,origin=(0,0))
def toworld(g): return aff.rotate(g,DEG,origin=(0,0))

o=toframe(outline)
facade=0.3
inner=o.buffer(-facade)
print('inner bounds', [round(v,2) for v in inner.bounds], 'area', round(inner.area,2))
cores=[toframe(Polygon(c['polygon'])) for c in data['cores']]
# sample top/bottom of inner at x values
for x in [4,6,8,10,12,14,15.5,16.06,17,18.6,20,22,24,26,28,30,32,34,36,38,39]:
    ln=LineString([(x,-5),(x,12)])
    inter=inner.intersection(ln)
    if inter.is_empty:
        print(x,'empty'); continue
    ys=[]
    if inter.geom_type=='LineString': ys=[inter.coords[0][1],inter.coords[-1][1]]
    else:
        for g in inter.geoms: ys+= [g.coords[0][1],g.coords[-1][1]]
    print(x, [round(v,2) for v in sorted(ys)])
