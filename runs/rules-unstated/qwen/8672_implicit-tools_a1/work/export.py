import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
import build as B
from geom import to_xy

D = []
def door(u, v, w, kind):
    D.append({'at': (u, v), 'width': w, 'kind': kind})

WU0,WU1,WV0,WV1 = B.WU0,B.WU1,B.WV0,B.WV1
MU0,MU1,MV0,MV1 = B.MU0,B.MU1,B.MV0,B.MV1
EU0,EU1,EV0,EV1 = B.EU0,B.EU1,B.EV0,B.EV1
G = B.GAL_V

# unit entrances
door(WU0, 18.70, 1.00, 'entrance')   # unit 2
door(15.60, G, 1.00, 'entrance')     # unit 0
door(25.10, G, 0.90, 'entrance')     # unit 1
door(33.60, G, 0.90, 'entrance')     # unit 3
door(43.15, G, 0.90, 'entrance')     # unit 4
door(EU1, 18.70, 1.00, 'entrance')   # unit 5
# unit 2
door(3.30, 12.00, 0.80, 'room')
door(2.40, 17.00, 0.80, 'room')
door(4.60, 17.00, 0.80, 'room')
door(6.80, 17.00, 0.80, 'room')
door(2.40, 18.60, 0.80, 'room')
door(4.30, 18.60, 0.80, 'room')
door(6.40, 19.30, 0.70, 'room')
# unit 0
door(15.60, WV0, 0.80, 'room')
door(17.20, WV0, 0.75, 'room')
door(17.60, 15.60, 0.80, 'room')
door(13.60, 15.60, 0.70, 'room')
# unit 1
door(25.10, 14.20, 0.80, 'room')
door(24.40, 15.40, 0.80, 'room')
door(MU0, 11.80, 0.80, 'room')
door(27.90, 13.60, 0.70, 'room')
# unit 3
door(33.60, 14.20, 0.80, 'room')
door(34.60, 15.40, 0.80, 'room')
door(34.60, 12.00, 0.80, 'room')
door(37.50, 14.20, 0.70, 'room')
# unit 4
door(43.15, 14.20, 0.80, 'room')
door(42.50, 15.40, 0.80, 'room')
door(EU0, 11.80, 0.80, 'room')
door(46.00, 13.60, 0.70, 'room')
# unit 5
door(50.40, 17.60, 0.80, 'room')
door(52.60, 18.40, 0.80, 'room')
door(50.40, 19.30, 0.80, 'room')
door(52.60, 12.00, 0.80, 'room')
door(53.80, 16.60, 0.80, 'room')
door(56.20, 16.60, 0.70, 'room')
door(53.25, 20.57, 0.70, 'room')
# stairs + lifts open onto the gallery
door(10.70, WV1, 0.90, 'room')
door(27.10, MV1, 0.90, 'room')
door(45.20, EV1, 0.90, 'room')
door(8.50, WV1, 0.90, 'room')
door(29.30, MV1, 0.90, 'room')
door(47.40, EV1, 0.90, 'room')

def rnd(p):
    return [round(p[0], 2), round(p[1], 2)]

from geom import OUT
walls = []
for (p, q, t) in B.walls_uv:
    a, b = to_xy(p), to_xy(q)
    inter = LineString([a, b]).intersection(OUT)
    pieces = list(inter.geoms) if hasattr(inter, 'geoms') else ([inter] if not inter.is_empty else [])
    for pc in pieces:
        if pc.length < 0.02:
            continue
        cs = list(pc.coords)
        walls.append({'path': [rnd(cs[0]), rnd(cs[-1])], 'thickness': round(t, 2)})
labels = []
for r in B.rooms:
    lp = B.label_point(r)
    lab = {'at': rnd(to_xy((lp.x, lp.y))), 'type': r['type']}
    if r['unit'] is not None:
        lab['unit'] = r['unit']
    labels.append(lab)
doors = [{'at': rnd(to_xy(d['at'])), 'width': d['width'], 'kind': d['kind']} for d in D]

out = {'facade': B.F, 'walls': walls, 'labels': labels, 'doors': doors}
json.dump(out, open('/home/agent/work/layout.json', 'w'), indent=1)
print('walls', len(walls), 'labels', len(labels), 'doors', len(doors))
