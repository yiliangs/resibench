import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
from shapely import affinity

DATA = json.load(open('/home/agent/work/dev/input.json'))

def poly(p):
    if isinstance(p, dict):
        return Polygon(p['exterior'], p.get('holes', []))
    return Polygon(p)

OUT = poly(DATA['outline'])
CORES = [(c['type'], poly(c['polygon'])) for c in DATA['cores']]

# fit axis angle from long outline edges
def fit_angle():
    num = 0.0; den = 0.0
    pts = DATA['outline']
    n = len(pts)
    for i in range(n):
        x1, y1 = pts[i]; x2, y2 = pts[(i+1) % n]
        dx, dy = x2-x1, y2-y1
        L = math.hypot(dx, dy)
        if L > 2.0 and abs(dy) > abs(dx)*3:
            # slope dx/dy
            num += (dx/dy)*L*L
            den += L*L
    return num/den

SLOPE = fit_angle()
TH = math.atan(-SLOPE)   # axis dir = (-sin th, cos th)
C, S = math.cos(TH), math.sin(TH)

def to_uv(p):
    x, y = p
    return (x*C + y*S, -x*S + y*C)

def to_xy(p):
    u, v = p
    return (u*C - v*S, u*S + v*C)

def rot_poly(g, inv=False):
    f = to_xy if inv else to_uv
    if g.geom_type == 'Polygon':
        return Polygon([f(p) for p in g.exterior.coords],
                       [[f(p) for p in h.coords] for h in g.interiors])
    raise ValueError(g.geom_type)

OUT_UV = rot_poly(OUT)
CORES_UV = [(t, rot_poly(g)) for t, g in CORES]

if __name__ == '__main__':
    print('slope', SLOPE, 'angle deg', math.degrees(TH))
    print('outline uv bounds', OUT_UV.bounds, 'area', OUT_UV.area)
    print('--- outline uv ---')
    for p in OUT_UV.exterior.coords:
        print('  %.3f %.3f' % p)
    print('--- cores uv ---')
    for t, g in CORES_UV:
        print(t, ['%.3f' % b for b in g.bounds], 'area %.2f' % g.area)
        print('   ', [('%.2f' % a, '%.2f' % b) for a, b in g.exterior.coords])
