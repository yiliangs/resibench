import json, numpy as np
from shapely.geometry import Point
from shapely.ops import unary_union
import check, layout_def as LD
from geom import W, OUT, CORES

walls, labels, doors, rows, nets, comps, reg_of, problems = check.evaluate(verbose=False)
assert not [p for p in problems if 'no window' not in p], problems

# label points: inside the real (wall-clipped) space
labels = []
for r, s, a, i in rows:
    p = s.intersection(r['poly']).representative_point()
    labels.append(dict(at=[p.x, p.y], type=r['type'], unit=r['unit']))

def wpt(p):
    q = W(p)
    return [float(round(q[0], 2)), float(round(q[1], 2))]

out = {
    'facade': LD.FACADE,
    'walls': [{'path': [wpt(p) for p in w['path']], 'thickness': w['thickness']} for w in walls],
    'labels': [{'at': wpt(l['at']), 'type': l['type'], **({'unit': l['unit']} if l['unit'] is not None else {})} for l in labels],
    'doors': [{'at': wpt(d['at']), 'width': d['width'], 'kind': d['kind']} for d in doors],
}
json.dump(out, open('/home/agent/work/layout.json', 'w'), separators=(',', ':'))
print('wrote layout.json:', len(out['walls']), 'walls,', len(out['labels']), 'labels,', len(out['doors']), 'doors')

# corridor traversal width test (local frame)
pub = unary_union([s for r, s, a, i in rows if r['unit'] is None])
for w in (1.2, 1.25):
    er = pub.buffer(-w/2.0, join_style=2)
    n = len([g for g in (er.geoms if hasattr(er, 'geoms') else [er]) if g.area > 1e-9])
    print(f'corridor eroded by {w/2}: {n} component(s)')
