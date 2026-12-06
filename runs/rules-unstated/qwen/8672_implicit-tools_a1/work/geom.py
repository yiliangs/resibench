import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from shapely import affinity

DATA = json.load(open('/home/agent/work/input.json'))
OUT = Polygon(DATA['outline'])

S = -0.175
N = math.sqrt(1 + S * S)
C = 1.0 / N
SN = S / N
# u = C*x - SN*y ; v = SN*x + C*y   (rotation by -theta where tan theta = S)
def to_uv(p):
    x, y = p
    return (C * x + SN * y, -SN * x + C * y)
def to_xy(p):
    u, v = p
    return (C * u - SN * v, SN * u + C * v)

def poly_uv(poly):
    if isinstance(poly, dict):
        return Polygon([to_uv(p) for p in poly['exterior']],
                       [[to_uv(p) for p in h] for h in poly.get('holes', [])])
    return Polygon([to_uv(p) for p in poly])

OUT_UV = poly_uv(DATA['outline'])
CORES_UV = [(c['type'], poly_uv(c['polygon'])) for c in DATA['cores']]

if __name__ == '__main__':
    print('plate area', OUT.area, OUT_UV.area)
    print('uv bounds', OUT_UV.bounds)
    print('--- outline in uv (u,v) ---')
    for p in DATA['outline']:
        u, v = to_uv(p)
        print(f'{p[0]:6.2f} {p[1]:6.2f}   ->  {u:7.3f} {v:7.3f}')
    print('--- cores uv bounds ---')
    tot = 0
    for t, g in CORES_UV:
        b = g.bounds
        tot += g.area
        print(f'{t:10s} u[{b[0]:7.3f},{b[2]:7.3f}] v[{b[1]:7.3f},{b[3]:7.3f}] area {g.area:6.2f}')
    print('core total', tot)
    print('perimeter', OUT.length)
