import json, math
from shapely.geometry import Polygon
from shapely import affinity

TH = 39.35
def rot(p):
    return affinity.rotate(p, -TH, origin=(0,0))
def inv(p):
    return affinity.rotate(p, TH, origin=(0,0))

data = json.load(open('/home/agent/work/input.json'))
out = Polygon(data['outline'])
core = data['cores'][0]['polygon']
cp = Polygon(core['exterior'], core['holes'])
o = rot(out); c = rot(cp)
print('outline local bounds', o.bounds)
print('core local bounds', c.bounds)
print('OUTLINE')
for x,y in o.exterior.coords:
    print(round(x,3), round(y,3))
print('CORE ext')
for x,y in c.exterior.coords:
    print(round(x,3), round(y,3))
print('CORE hole')
for x,y in c.interiors[0].coords:
    print(round(x,3), round(y,3))
