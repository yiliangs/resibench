import json
from shapely.geometry import Polygon, LineString, box
from shapely.ops import unary_union

d = json.load(open('/home/agent/work/input.json'))
out = Polygon(d['outline'])
print('area', out.area, 'bounds', out.bounds, 'valid', out.is_valid)
for c in d['cores']:
    p = Polygon(c['polygon'])
    print(c['type'], 'area', round(p.area, 2), 'bounds', tuple(round(v, 2) for v in p.bounds), 'inside outline', out.contains(p))

# horizontal strips: for each y, x-intervals of interior
def intervals(y):
    line = LineString([(-5, y), (30, y)])
    inter = out.intersection(line)
    res = []
    if inter.is_empty:
        return res
    geoms = inter.geoms if hasattr(inter, 'geoms') else [inter]
    for g in geoms:
        xs = [p[0] for p in g.coords]
        res.append((round(min(xs), 2), round(max(xs), 2)))
    return res

for y in [x * 0.5 for x in range(0, 84)]:
    print(y, intervals(y))
