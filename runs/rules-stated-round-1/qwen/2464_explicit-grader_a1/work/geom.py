import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union

data = json.loads(open('/home/agent/work/prompt.md').read().split('```json')[1].split('```')[0])
OUTLINE = data['outline']
ANG = math.radians(24.51)
C, S = math.cos(ANG), math.sin(ANG)

def to_uv(p):
    x, y = p
    return (x*C + y*S, -x*S + y*C)

def to_xy(p):
    u, v = p
    return (u*C - v*S, u*S + v*C)

poly_uv = Polygon([to_uv(p) for p in OUTLINE])
cores_uv = []
for core in data['cores']:
    p = core['polygon']
    if isinstance(p, dict):
        ext = [to_uv(q) for q in p['exterior']]
        holes = [[to_uv(q) for q in h] for h in p.get('holes', [])]
        cores_uv.append((core['type'], Polygon(ext, holes)))
    else:
        cores_uv.append((core['type'], Polygon([to_uv(q) for q in p])))

if __name__ == '__main__':
    print('plate area', poly_uv.area)
    print('perimeter', poly_uv.length)
    ca = sum(g.area for _, g in cores_uv)
    print('cores area', ca)
    for t, g in cores_uv:
        print(t, round(g.area, 2), [round(x, 2) for x in g.bounds])
    facade = poly_uv.difference(poly_uv.buffer(-0.3, join_style=2))
    print('facade band area 0.3:', facade.area)
    print('usable after facade+cores:', poly_uv.area - facade.area - ca)
