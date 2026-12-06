import json, math
from shapely.geometry import Polygon

data = json.loads(open('/home/agent/work/prompt.md').read().split('```json')[1].split('```')[0])
outline = data['outline']
cores = data['cores']

theta = math.atan2(1.39, 11.92)
c, s = math.cos(theta), math.sin(theta)
# local frame anchored at (6.32, 0)
def to_local(p):
    x, y = p[0]-6.32, p[1]-0.0
    return (x*c + y*s, -x*s + y*c)
def to_global(p):
    u, v = p
    return (u*c - v*s + 6.32, u*s + v*c)

print("theta deg", math.degrees(theta))
print("outline local:")
for p in outline:
    u, v = to_local(p)
    print(f"  ({u:7.3f}, {v:7.3f})   global {p}")
for core in cores:
    print(core['type'], "local:")
    for p in core['polygon']:
        u, v = to_local(p)
        print(f"  ({u:7.3f}, {v:7.3f})")
poly = Polygon(outline)
print("area", poly.area)
