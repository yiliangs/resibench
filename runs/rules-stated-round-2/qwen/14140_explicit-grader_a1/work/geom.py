import json, math
from shapely.geometry import Polygon, MultiPolygon, Point, LineString, box
from shapely.ops import unary_union, polygonize
from shapely import affinity

DATA = json.loads(open('/home/agent/work/prompt.md').read().split('```json')[1].split('```')[0])
OUTLINE = DATA['outline']
CORES = DATA['cores']
PLATE = DATA['plate_area']

# main direction from staircase 1 long edge
import numpy as np
dx, dy = 9.39-8.1, 10.43-8.47
L = math.hypot(dx,dy)
U = (dx/L, dy/L)          # along strip (s)
V = (dy/L, -dx/L)         # across strip (t), toward SE
TH = math.atan2(dy,dx)

def to_local(p):
    return (p[0]*U[0]+p[1]*U[1], p[0]*V[0]+p[1]*V[1])
def to_global(p):
    s,t = p
    return (s*U[0]+t*V[0], s*U[1]+t*V[1])

def poly_local(pts):
    return [to_local(p) for p in pts]

OL = poly_local(OUTLINE)
ol_poly = Polygon(OL)
core_polys = []
for c in CORES:
    pg = c['polygon']
    if isinstance(pg, dict):
        ext = poly_local(pg['exterior'])
        holes = [poly_local(h) for h in pg.get('holes',[])]
        core_polys.append((c['type'], Polygon(ext, holes)))
    else:
        core_polys.append((c['type'], Polygon(poly_local(pg))))

if __name__ == '__main__':
    print('theta deg', math.degrees(TH))
    print('outline local bbox', ol_poly.bounds)
    for t,p in core_polys:
        print(t, [tuple(round(x,3) for x in q) for q in p.exterior.coords], 'area', round(p.area,3))
    # facade inner faces: sample outline edges
    print('--- outline local vertices ---')
    for p in OL:
        print(round(p[0],3), round(p[1],3))
