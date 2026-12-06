import json, math
from shapely.geometry import Polygon, box
from shapely import affinity
from shapely.ops import unary_union

data = json.load(open('input.json'))
TH = 6.34
def rot(p): return affinity.rotate(p, TH, origin=(0,0))
def inv(p): return affinity.rotate(p, -TH, origin=(0,0))

outline = rot(Polygon(data['outline']))
cores = [rot(Polygon(c['polygon'])) for c in data['cores']]
coreU = unary_union(cores)
facade = 0.3
inner = outline.buffer(-facade, join_style=2)
free = inner.difference(coreU)
print('inner area', round(inner.area,2), 'free (minus cores)', round(free.area,2))

def zone(x0,y0,x1,y1,name):
    z = free.intersection(box(x0,y0,x1,y1))
    print(name, round(z.area,2))
    return z

# south zone below corridor
zone(0,0,16,12.15,'south v<12.15')
zone(0,0,16,11.0,'south v<11.0')
# north zones
zone(0,13.45,6.0,29,'NW u<6')
zone(6.0,13.45,8.47,19.61,'mid u6-8.47 v13.45-19.61')
zone(6.0,19.83,16,29,'NE u>6 v>19.83')
zone(8.3,15.53,16,19.61,'E-mid u>8.3 v15.53-19.61')
zone(0,13.45,8.47,29,'west-north u<8.47')
zone(8.47,17.0,16,29,'east-north u>8.47 v>17')
zone(4.7,12.15,13.0,13.45,'corridor strip')
