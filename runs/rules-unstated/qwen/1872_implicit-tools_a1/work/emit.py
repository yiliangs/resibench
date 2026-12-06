import json, subprocess, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from geom import to_xy, INP

subprocess.run(['python3', '/home/agent/work/build.py'], check=True)
d = json.load(open('/home/agent/work/design_uv.json'))

def r2(p):
    q = to_xy(p)
    return [round(float(q[0]), 2), round(float(q[1]), 2)]

out = {'facade': 0.3, 'walls': [], 'labels': [], 'doors': []}
for path, t in d['walls']:
    out['walls'].append({'path': [r2(p) for p in path], 'thickness': round(t, 2)})
for at, t, u in d['labels']:
    lab = {'at': r2(at), 'type': t}
    if u is not None:
        lab['unit'] = u
    out['labels'].append(lab)
for at, w, k in d['doors']:
    out['doors'].append({'at': r2(at), 'width': round(w, 2), 'kind': k})

json.dump(out, open('/home/agent/work/layout.json', 'w'))

# ---- validate in xy ----
outline = Polygon(INP['outline'])
cores = [Polygon(c['polygon']) for c in INP['cores']]
core_union = unary_union(cores)
FAC = 0.3
facade_band = outline.difference(outline.buffer(-FAC))
half = unary_union([LineString(w['path']).buffer(w['thickness'] / 2, cap_style=2)
                    for w in out['walls'] if w['thickness'] > 0])
full = unary_union([LineString(w['path']).buffer(w['thickness'], cap_style=2)
                    for w in out['walls'] if w['thickness'] > 0])
print('--- xy validation ---')
print('max wall thickness', max(w['thickness'] for w in out['walls']), 'facade', FAC)
bad = 0
for lab in out['labels']:
    p = Point(lab['at'])
    if not outline.contains(p) or facade_band.contains(p) or half.contains(p) or core_union.contains(p):
        print('BAD label', lab); bad += 1
for dr in out['doors']:
    p = Point(dr['at'])
    if not any(LineString(w['path']).distance(p) < 0.03 for w in out['walls']):
        print('BAD door', dr); bad += 1
for c in cores:
    a = c.intersection(half).area
    if a > 0.12:
        print('core encroachment', round(a, 3))
# coverage: rooms approximated by labels' unit regions is complex; use wall+facade+core+door union lower bound
door_buf = unary_union([Point(dr['at']).buffer(dr['width'] / 2) for dr in out['doors']])
print('labels', len(out['labels']), 'doors', len(out['doors']), 'walls', len(out['walls']), 'bad', bad)
print('entrance doors', sum(1 for dr in out['doors'] if dr['kind'] == 'entrance'))
