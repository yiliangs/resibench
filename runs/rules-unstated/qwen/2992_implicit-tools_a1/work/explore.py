import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import split
import shapely.affinity as aff

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
print('plate area', outline.area, 'perimeter', outline.length)

def rot(p, deg):
    return aff.rotate(p, -deg, origin=(0,0))

for deg in (25.0, 28.7):
    print('=== frame', deg)
    o = rot(outline, deg)
    print('outline:', [(round(x,2),round(y,2)) for x,y in o.exterior.coords])
    for c in data['cores']:
        g = rot(Polygon(c['polygon']), deg)
        print(c['type'], [(round(x,2),round(y,2)) for x,y in g.exterior.coords], 'area', round(g.area,2))

# split plate by stair west and east edges extended
stair = Polygon(data['cores'][3]['polygon'])
print('stair area', stair.area)
# stair edges in 25 frame
s25 = rot(stair, 25)
print('stair25 bounds', s25.bounds)
# extend vertical lines at stair minx and maxx in 25 frame, rotate back
minx, miny, maxx, maxy = s25.bounds
for x in (minx, maxx):
    ln = LineString([(x, -20), (x, 40)])
    ln = aff.rotate(ln, 25, origin=(0,0))
    parts = split(outline, ln)
    print('split at', x, [round(p.area,2) for p in parts.geoms])
