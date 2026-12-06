import json, math
from shapely.geometry import Polygon
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
th = math.atan2(21.67-20.89, 15.28-13.57)
c, s = math.cos(th), math.sin(th)
def to_st(p):
    x, y = p
    return (round(x*c + y*s, 3), round(-x*s + y*c, 3))

for core in data['cores']:
    print(core['type'])
    print('  xy:', core['polygon'])
    print('  st:', [to_st(p) for p in core['polygon']])

outline = Polygon(data['outline'])
for f in (0.2, 0.3, 0.4, 0.45):
    er = outline.buffer(-f, join_style=2)
    print('facade', f, 'band area %.2f' % (outline.area - er.area))
print('perimeter %.2f' % outline.length)

# step location: examine outline vertices with s in [40,43]
ost = [to_st(p) for p in data['outline']]
print('vertices near step:')
for p, q in zip(data['outline'], ost):
    if 40.5 < q[0] < 43.5:
        print('  xy', p, 'st', q)
