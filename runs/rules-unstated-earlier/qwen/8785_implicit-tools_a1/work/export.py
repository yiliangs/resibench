import json, math
from shapely.geometry import Point
import check as C, design as D
from frame import to_world

def r2(p):
    return [round(p[0], 2), round(p[1], 2)]

walls, faces, solid, labels, net, used = C.analyse(verbose=False)

# unique local junction points -> rounded world points
pts = {}
def wpt(p):
    k = (round(p[0], 6), round(p[1], 6))
    if k not in pts:
        pts[k] = r2(to_world(p))
    return pts[k]

jwalls = []
for o, c, u, v, t in walls:
    if t == 0:
        continue
    path = D.path_of(o, c, u, v)
    jwalls.append({'path': [wpt(path[0]), wpt(path[1])], 'thickness': round(t, 2),
                   '_local': (o, c, u, v, t)})

jlabels = []
for l in labels:
    d = {'at': wpt(l['at']), 'type': l['typ']}
    if l['unit'] is not None:
        d['unit'] = l['unit']
    jlabels.append(d)

jdoors = []
for o, c, s, w, kind in D.DOORS:
    hit = None
    for ww in jwalls:
        oo, cc, u, v, t = ww['_local']
        if oo == o and abs(cc-c) < 1e-6 and u-1e-6 <= s <= v+1e-6:
            hit = ww; break
    if hit is None:
        raise SystemExit(f'door without wall {o} {c} {s}')
    oo, cc, u, v, t = hit['_local']
    f = (s-u)/(v-u)
    a, b = hit['path']
    p = [a[0]+(b[0]-a[0])*f, a[1]+(b[1]-a[1])*f]
    jdoors.append({'at': r2(p), 'width': round(w, 2), 'kind': kind})

for ww in jwalls:
    del ww['_local']
out = {'facade': D.F, 'walls': jwalls, 'labels': jlabels, 'doors': jdoors}
json.dump(out, open('/home/agent/work/layout.json', 'w'), separators=(',', ':'))
print('walls', len(jwalls), 'labels', len(jlabels), 'doors', len(jdoors))
