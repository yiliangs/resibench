import json, math
from shapely.geometry import Polygon, Point, LineString, MultiPolygon
from shapely.ops import unary_union

DATA = json.load(open('/home/agent/work/input.json'))
outline = Polygon(DATA['outline'])
cores = [Polygon(c['polygon']) for c in DATA['cores']]

# rotated frame aligned with left edge / cores
O = (0.0, 2.14)
ev = (2.55-0.0, 16.82-2.14)
L = math.hypot(*ev); ev = (ev[0]/L, ev[1]/L)
eu = (ev[1], -ev[0])
def to_uv(p):
    dx, dy = p[0]-O[0], p[1]-O[1]
    return (dx*eu[0]+dy*eu[1], dx*ev[0]+dy*ev[1])
def to_xy(u, v):
    return (O[0]+u*eu[0]+v*ev[0], O[1]+u*eu[1]+v*ev[1])

print('plate area', outline.area)
print('outline uv:')
for p in DATA['outline']:
    print('  ', [round(c,3) for c in to_uv(p)])
for i,c in enumerate(cores):
    print('core', i, DATA['cores'][i]['type'], 'area', round(c.area,3))
    print('  uv:', [[round(x,3) for x in to_uv(p)] for p in DATA['cores'][i]['polygon']])
