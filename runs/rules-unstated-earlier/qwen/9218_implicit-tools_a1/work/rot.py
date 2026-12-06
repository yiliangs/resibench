import json, math
from shapely.geometry import Polygon
from shapely import affinity

data = json.load(open('/home/agent/work/input.json'))
TH = 22.13

def rot(pts, th=TH):
    c, s = math.cos(math.radians(-th)), math.sin(math.radians(-th))
    return [[round(x*c - y*s, 3), round(x*s + y*c, 3)] for x, y in pts]

print('OUTLINE rotated:')
for p in rot(data['outline']):
    print(p)
for core in data['cores']:
    pg = core['polygon']
    if isinstance(pg, dict):
        print(core['type'], 'ext', rot(pg['exterior']))
        for h in pg['holes']:
            print('  hole', rot(h))
    else:
        print(core['type'], rot(pg))

o = Polygon(rot(data['outline']))
print('bbox', o.bounds, 'area', o.area)
