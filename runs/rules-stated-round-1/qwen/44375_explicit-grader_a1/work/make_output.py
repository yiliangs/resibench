import json
from geom import to_world
from shapely.geometry import Point, LineString
import plan

def wp(pt):
    p = to_world(Point(pt))
    return [round(p.x, 2), round(p.y, 2)]

out = {'facade': 0.3, 'walls': [], 'labels': [], 'doors': []}
for w in plan.W:
    out['walls'].append({'path': [wp(p) for p in w['path']], 'thickness': w['thickness']})
for l in plan.LB:
    d = {'at': wp(l['at']), 'type': l['type']}
    if 'unit' in l: d['unit'] = l['unit']
    out['labels'].append(d)
for d in plan.DR:
    out['doors'].append({'at': wp(d['at']), 'width': d['width'], 'kind': d['kind']})

json.dump(out, open('layout.json', 'w'))
print('wrote layout.json:', len(out['walls']), 'walls,', len(out['labels']), 'labels,', len(out['doors']), 'doors')
