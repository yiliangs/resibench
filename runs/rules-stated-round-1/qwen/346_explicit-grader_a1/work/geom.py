import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from shapely import affinity
import numpy as np

DATA = json.load(open('/home/agent/work/input.json'))
THETA = 31.98927243459053
T = math.radians(THETA)
C, S = math.cos(T), math.sin(T)

def to_local(p):
    x, y = p
    return (x*C + y*S, -x*S + y*C)

def to_global(p):
    x, y = p
    return (x*C - y*S, x*S + y*C)

OUT = Polygon([to_local(p) for p in DATA['outline']])
CORE = Polygon([to_local(p) for p in DATA['cores'][0]['polygon']['exterior']],
               [[to_local(p) for p in h] for h in DATA['cores'][0]['polygon']['holes']])

if __name__ == '__main__':
    for f in (0.3, 0.35, 0.4, 0.45):
        inter = OUT.buffer(-f, join_style=2)
        print(f"facade {f}: interior area {inter.area:.2f}, minus core {inter.difference(CORE).area:.2f}")
    inter = OUT.buffer(-0.4, join_style=2)
    print("interior bounds", inter.bounds)
    # vertical extents at various x
    for x in (6.0, 7.0, 9.0, 9.6, 10.0, 13.0, 13.4, 14.6, 15.5, 15.8, 19.0, 19.3, 19.6, 22.0, 22.9):
        seg = inter.intersection(LineString([(x, -10), (x, 15)]))
        print(x, [tuple(round(v,2) for v in c) for c in (seg.coords if seg.geom_type=='LineString' else [])] if seg.geom_type=='LineString' else seg.geom_type)
