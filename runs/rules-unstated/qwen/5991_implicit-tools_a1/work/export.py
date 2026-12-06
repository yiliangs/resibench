import json
from rot import to_xy
from geom import OUTLINE, CORES
from verify import check

L = json.load(open('/home/agent/work/layout_uv.json'))

def r2(p):
    x, y = to_xy(p[0], p[1])
    return [round(x, 2), round(y, 2)]

out = {'facade': L['facade'], 'walls': [], 'labels': [], 'doors': []}
from shapely.geometry import LineString, Polygon
from rot import rot_poly
for w in L['walls']:
    pts = [r2(p) for p in w['path']]
    closed = len(pts) > 2 and pts[0] == pts[-1]
    if closed:
        out['walls'].append({'path': pts, 'thickness': w['thickness']})
        continue
    ls = LineString(pts)
    inter = ls.intersection(OUTLINE)
    geoms = [inter] if inter.geom_type == 'LineString' else list(getattr(inter, 'geoms', []))
    for g in geoms:
        if g.geom_type != 'LineString' or g.length < 0.05:
            continue
        cp = [[round(x, 2), round(y, 2)] for x, y in g.coords]
        out['walls'].append({'path': cp, 'thickness': w['thickness']})
for l in L['labels']:
    d = {'at': r2(l['at']), 'type': l['type']}
    if l['unit'] is not None:
        d['unit'] = l['unit']
    out['labels'].append(d)
for d in L['doors']:
    out['doors'].append({'at': r2(d['at']), 'width': d['width'], 'kind': d['kind']})

json.dump(out, open('/home/agent/work/layout.json', 'w'), indent=1)
check(out, OUTLINE, CORES, 'WORLD')
