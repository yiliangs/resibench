import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely import affinity
from shapely.ops import unary_union

inp = json.load(open('/home/agent/work/input.json'))
P = Polygon(inp['outline'])
ANG = math.degrees(math.atan2(31.2-37.66, 14.74-7.9))  # -43.363
def to_local(g): return affinity.rotate(g, -ANG, origin=(0,0))
def to_world(g): return affinity.rotate(g, ANG, origin=(0,0))
PL = to_local(P)
cores = []
for c in inp['cores']:
    poly = c['polygon']
    if isinstance(poly, dict):
        Q = Polygon(poly['exterior'], poly.get('holes',[]))
    else:
        Q = Polygon(poly)
    cores.append((c['type'], to_local(Q)))

def facade_v(u):
    line = LineString([(u,-5),(u,45)])
    inter = PL.intersection(line)
    ys = []
    if inter.is_empty: return None
    geoms = inter.geoms if hasattr(inter,'geoms') else [inter]
    for g in geoms:
        for x,y in g.coords: ys.append(y)
    return min(ys), max(ys)

for u in [-20.5,-19,-15,-12,-11,-10.9,-9,-8.2,-7,-5,-3,-2,-1,0,0.2,1,2,2.6,4,6,6.9,8,9,9.2,10,11.7,12,14,16,18.3,19,20.5,21.5]:
    print(u, facade_v(u))
print('perimeter', P.length)
print('core areas', [(t, round(q.area,2)) for t,q in cores])
