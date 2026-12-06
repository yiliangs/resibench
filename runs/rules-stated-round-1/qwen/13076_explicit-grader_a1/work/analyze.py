import json, math
from shapely.geometry import Polygon, MultiPolygon, Point, LineString
from shapely.ops import unary_union
from shapely.affinity import rotate

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
print('area', outline.area, data['plate_area'])
print('valid', outline.is_valid)

# edge directions
coords = list(outline.exterior.coords)
import collections
tot = 0
groups = collections.defaultdict(float)
for a,b in zip(coords[:-1], coords[1:]):
    dx, dy = b[0]-a[0], b[1]-a[1]
    L = math.hypot(dx,dy)
    ang = math.degrees(math.atan2(dy,dx)) % 180
    tot += L
    groups[round(ang,1)] += L
for k in sorted(groups, key=lambda k:-groups[k])[:15]:
    print(k, round(groups[k],2), round(100*groups[k]/tot,1))
print('perimeter', tot)
