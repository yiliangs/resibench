import json, math
from shapely.geometry import Polygon, box
from shapely import affinity
from shapely.ops import unary_union

data = json.load(open('input.json'))
TH = 6.34
def rot(p): return affinity.rotate(p, TH, origin=(0,0))
outline = rot(Polygon(data['outline']))
inner = outline.buffer(-0.3, join_style=2)
print('inner vertices (rotated frame):')
for x,y in inner.exterior.coords:
    print(round(x,2), round(y,2))
