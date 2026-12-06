import json, math
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
inp = json.loads(open('input.json').read())
theta = 6.9
c = math.cos(math.radians(-theta)); s = math.sin(math.radians(-theta))
def rot(p): return (p[0]*c - p[1]*s, p[0]*s + p[1]*c)
P = Polygon([rot(p) for p in inp['outline']])
cores = [Polygon([rot(p) for p in core['polygon']]) for core in inp['cores']]
stair1, shaft, stair2 = cores
free = P.buffer(-0.3, join_style=2).difference(unary_union(cores))

def clip(b): return free.intersection(b)
# corridor
corrA = clip(box(19.05,20.0,20.35,29.68))
corrB = clip(box(19.95,12.74,21.25,21.0))
corr = unary_union([corrA,corrB])
print("corridor area", corr.area, "connected", corr.geom_type)
# units
u3 = clip(box(-100,-100,100,10.4))
u1 = unary_union([clip(box(-100,12.74,19.95,20.0)), clip(box(-100,20.0,19.05,21.0)), clip(box(-100,10.4,15.01,12.74))])
u2 = unary_union([clip(box(10.81,21.0,19.05,29.68)), clip(box(-100,21.0,10.81,28.6))])
u0 = unary_union([clip(box(-100,32.05,100,100)), clip(box(-100,28.6,10.81,32.05))])
for name,u in [("u0",u0),("u1",u1),("u2",u2),("u3",u3)]:
    print(name, "gross", round(u.area,2), "bounds", tuple(round(v,2) for v in u.bounds))
used = unary_union([corr,u0,u1,u2,u3])
print("unused free:", round(free.difference(used).area,3))
print("overlap check:", round(used.area - sum(x.area for x in [corr,u0,u1,u2,u3]),3))
# leftover pieces
left = free.difference(used)
if not left.is_empty:
    for g in (left.geoms if left.geom_type=='MultiPolygon' else [left]):
        print("  leftover", round(g.area,3), tuple(round(v,2) for v in g.bounds))
