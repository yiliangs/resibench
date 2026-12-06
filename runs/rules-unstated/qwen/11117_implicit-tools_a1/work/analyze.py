import json, math
from shapely.geometry import Polygon, LineString
from shapely import affinity

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
print('area', outline.area)

# long edge direction from (12.94,55.25) to (42.35,7.76)
dx, dy = 42.35-12.94, 7.76-55.25
ang = math.degrees(math.atan2(dy, dx))
print('axis angle', ang)
L = math.hypot(dx, dy)
print('long edge length', L)

# rotate so axis is +x direction; anchor at (12.94,55.25)
def to_local(p):
    x, y = p[0]-12.94, p[1]-55.25
    c, s = math.cos(-math.radians(ang)), math.sin(-math.radians(ang))
    return (x*c - y*s, x*s + y*c)

ol = [to_local(p) for p in data['outline']]
print('outline local:')
for p in ol: print('  %.2f %.2f' % p)
for core in data['cores']:
    cl = [to_local(p) for p in core['polygon']]
    print(core['type'], 'local:')
    for p in cl: print('  %.2f %.2f' % p)
    print('  area', Polygon(core['polygon']).area)
