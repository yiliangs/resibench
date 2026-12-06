import json, math
from shapely.geometry import Polygon, MultiPolygon, LineString, Point
from shapely.ops import unary_union, split
from shapely import affinity

inp = json.load(open('/home/agent/work/input.json'))
ang = math.atan2(14.87, -6.81) - math.pi/2
U = (math.cos(ang), math.sin(ang)); V = (-math.sin(ang), math.cos(ang)); O = (6.81, 0.0)

def toloc(p):
    dx, dy = p[0]-O[0], p[1]-O[1]
    return (dx*U[0]+dy*U[1], dx*V[0]+dy*V[1])
def toglob(p):
    return (O[0]+p[0]*U[0]+p[1]*V[0], O[1]+p[0]*U[1]+p[1]*V[1])

OUT = Polygon(inp['outline'])
CORES = [Polygon(c['polygon']) for c in inp['cores']]
CORE_LOC = [Polygon([toloc(p) for p in c['polygon']]) for c in inp['cores']]

def rect(x0,y0,x1,y1):
    return Polygon([(x0,y0),(x1,y0),(x1,y1),(x0,y1)])

def net_area(room_poly, walls, facade):
    # subtract half-thickness of each wall that borders, and full facade band
    inner = OUT.buffer(-facade)
    p = room_poly.intersection(inner)
    for w in walls:
        path, t = w
        if t>0:
            band = LineString(path).buffer(t/2.0, cap_style=2, join_style=2)
            p = p.difference(band)
    return p

def summarize(rooms, walls, facade):
    # rooms: list of (unit, type, polygon_local)
    inner = OUT.buffer(-facade)
    wallband = unary_union([LineString(w[0]).buffer(w[1]/2.0, cap_style=2, join_style=2) for w in walls if w[1]>0])
    res = {}
    for unit,typ,poly in rooms:
        p = poly.intersection(inner).difference(wallband)
        res.setdefault(unit, {})[typ] = res.setdefault(unit, {}).get(typ,0)+p.area
    return res
