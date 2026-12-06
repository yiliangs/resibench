import json, math
from shapely.geometry import Polygon

data = json.load(open('/home/agent/work/input.json'))
OUTLINE = Polygon(data['outline'])
O = (12.34, 0.0)
dx, dy = 32.77-12.34, 29.13-0.0
L = math.hypot(dx, dy)
D = (dx/L, dy/L)
N = (-D[1], D[0])

def to_local(p):
    x, y = p[0]-O[0], p[1]-O[1]
    return (x*D[0]+y*D[1], x*N[0]+y*N[1])

def to_global(p):
    u, v = p
    return (O[0]+u*D[0]+v*N[0], O[1]+u*D[1]+v*N[1])

def core_poly(c):
    poly = c['polygon']
    if isinstance(poly, dict):
        return Polygon(poly['exterior'], poly['holes'])
    return Polygon(poly)

CORES = [core_poly(c) for c in data['cores']]
