import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import polygonize, unary_union
from shapely import affinity

DATA = json.load(open('/home/agent/work/input.json'))
outline = Polygon(DATA['outline'])
FAC = 0.3
interior = outline.buffer(-FAC, join_style=2)

def core_poly(c):
    p = c['polygon']
    if isinstance(p, dict):
        return Polygon(p['exterior'], p.get('holes', []))
    return Polygon(p)
cores = [core_poly(c) for c in DATA['cores']]

# rotation: plate long axis tilted; left edge (2.77,2.04)->(0.3,42.8)
TH = math.atan2(2.47, 40.76)
C, S = math.cos(TH), math.sin(TH)
def to_rot(p):
    x, y = p
    return (x*C + y*S, -x*S + y*C)
def to_orig(p):
    u, v = p
    return (round(u*C - v*S, 2), round(u*S + v*C, 2))

# interior bounds in rotated frame
ib = interior.bounds
# sample interior edges to get usable bounds
print('interior rot bounds approx:', to_rot((ib[0], ib[1])), to_rot((ib[2], ib[3])))
for c in cores:
    xs = [to_rot(p) for p in c.exterior.coords]
    us = [p[0] for p in xs]; vs = [p[1] for p in xs]
    print('core rot u,v:', round(min(us),3), round(max(us),3), round(min(vs),3), round(max(vs),3))
