import json
import numpy as np
from shapely.geometry import Polygon, Point, box, LineString
from shapely.ops import unary_union

data = json.loads(open('/home/agent/work/prompt.md').read().split('```json')[1].split('```')[0])
lay = json.load(open('/home/agent/work/layout.json'))
O = Polygon(data['outline'])
cores = []
for c in data['cores']:
    p = c['polygon']
    if isinstance(p, dict): p = p['exterior']
    cores.append(Polygon(p))
core_u = unary_union(cores)
F = lay['facade']
fac = O.difference(O.buffer(-F))
wp = []
for w in lay['walls']:
    th = w['thickness']
    ls = LineString(w['path'])
    wp.append(ls.buffer(max(th, 0.004)/2, cap_style=2))
wu = unary_union(wp)
barrier = unary_union([fac, wu, core_u])
free = O.difference(barrier)
comps = [g for g in (free.geoms if free.geom_type=='MultiPolygon' else [free]) if g.area > 0.02]
net = {i:0 for i in range(data['units'])}
unmatched = []
lab_comps = set()
for lb in lay['labels']:
    p = Point(lb['at']); found = None
    for ci,c in enumerate(comps):
        if c.contains(p): found = ci; break
    if found is None: unmatched.append(lb); continue
    lab_comps.add(found)
    if 'unit' in lb and lb['type'] != 'balcony':
        net[lb['unit']] += comps[found].area
covered = unary_union([fac, wu, core_u] + [comps[i] for i in lab_comps]).area
print('GLOBAL NET', {k:round(v,1) for k,v in net.items()}, 'targets', [u['net_area'] for u in data['programme']])
print('coverage %', round(100*covered/O.area, 2))
print('unmatched labels', unmatched)
print('max wall th', max(w['thickness'] for w in lay['walls']), 'facade', F)
# door on-wall check
bad = []
for d in lay['doors']:
    p = Point(d['at'])
    if not wu.contains(p) and not fac.contains(p):
        bad.append(d)
print('doors not on wall band', bad)
# coordinate decimals
import re
txt = open('/home/agent/work/layout.json').read()
bad_dec = re.findall(r'\d+\.\d{3,}', txt)
print('coords >2 decimals', bad_dec[:5], 'count', len(bad_dec))
print('n walls', len(lay['walls']), 'n labels', len(lay['labels']), 'n doors', len(lay['doors']))
