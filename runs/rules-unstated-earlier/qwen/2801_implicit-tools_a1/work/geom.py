import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize
from shapely import affinity

DATA = json.load(open('/home/agent/work/input.json'))
OUT = Polygon(DATA['outline'])

# rotation: v across width (bottom edge direction), u along length
th = math.atan2(-2.08, 12.96)
C, S = math.cos(th), math.sin(th)
def to_uv(p):
    x, y = p
    return (S*-1*x + C*y, C*x + S*y)  # u = -S*x + C*y ; v = C*x + S*y
def to_xy(p):
    u, v = p
    return (C*v - S*u, S*v + C*u)

def poly_uv(poly):
    return Polygon([to_uv(p) for p in poly.exterior.coords])

OUT_UV = poly_uv(OUT)
CORES = []
for c in DATA['cores']:
    p = c['polygon']
    if isinstance(p, dict):
        CORES.append((c['type'], Polygon([to_uv(q) for q in p['exterior']],
                     [[to_uv(q) for q in h] for h in p.get('holes', [])])))
    else:
        CORES.append((c['type'], Polygon([to_uv(q) for q in p])))

if __name__ == '__main__':
    print('outline uv bounds', OUT_UV.bounds, 'area', OUT_UV.area)
    for t, p in CORES:
        print(t, [round(v, 3) for v in p.bounds], 'area', round(p.area, 2))
    # sample facade lines: for several u, find v extents of outline
    for u in [3, 5, 8, 11, 12.5, 14, 16, 20, 24, 28, 32, 34.5, 36, 38, 42, 45.5]:
        ln = LineString([(u, -3), (u, 18)])
        inter = ln.intersection(OUT_UV)
        if inter.is_empty:
            print(u, 'empty'); continue
        segs = []
        for g in (inter.geoms if hasattr(inter, 'geoms') else [inter]):
            cc = list(g.coords)
            segs.append((round(min(p[1] for p in cc), 2), round(max(p[1] for p in cc), 2)))
        print('u=', u, segs)
