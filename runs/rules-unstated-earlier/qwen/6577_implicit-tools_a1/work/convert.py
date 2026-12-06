import json
import numpy as np
from shapely.geometry import LineString, Point
import design as D
import layout_local as LL

def g(pt):
    x, y = D.G(pt[0], pt[1])
    return [round(x, 2), round(y, 2)]

walls = [{'path': [g(p) for p in w['path']], 'thickness': w['thickness']} for w in LL.walls]
labels = [{'at': g(L['at']), 'type': L['type'], **({'unit': L['unit']} if 'unit' in L else {})} for L in LL.labels]

# snap doors to nearest rounded wall centreline
def snap_door(dr):
    p = Point(g(dr['at']))
    best = None; bd = 1e9
    for w in walls:
        ls = LineString(w['path'])
        d = ls.distance(p)
        if d < bd:
            bd = d; best = ls
    pr = best.interpolate(best.project(p))
    return {'at': [round(pr.x, 2), round(pr.y, 2)], 'width': dr['width'], 'kind': dr['kind']}

doors = [snap_door(dr) for dr in LL.doors]

out = {'facade': 0.3, 'walls': walls, 'labels': labels, 'doors': doors}
json.dump(out, open('/home/agent/work/layout.json', 'w'))
print('wrote layout.json:', len(walls), 'walls', len(labels), 'labels', len(doors), 'doors')
