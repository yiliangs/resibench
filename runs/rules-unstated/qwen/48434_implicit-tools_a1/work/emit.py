import json, math
from shapely.geometry import LineString, Point, MultiLineString
from shapely import affinity
from checker import PL, ANG
import rooms

def tw(pt):
    p = affinity.rotate(Point(pt), ANG, origin=(0,0))
    return [round(p.x,2), round(p.y,2)]

def clip(path):
    g = LineString(path).intersection(PL)
    segs=[]
    if g.is_empty: return segs
    if isinstance(g, LineString):
        if g.length>1e-6: segs.append(list(g.coords))
    elif isinstance(g, MultiLineString):
        for ls in g.geoms:
            if ls.length>1e-6: segs.append(list(ls.coords))
    return segs

walls=[]
for w in rooms.W:
    for seg in clip(w['path']):
        walls.append({'path':[tw(p) for p in seg], 'thickness':w['thickness']})
labels=[{'at':tw(l['at']), 'type':l['type'], **({'unit':l['unit']} if 'unit' in l else {})} for l in rooms.L]
doors=[{'at':tw(d['at']), 'width':d['width'], 'kind':d['kind']} for d in rooms.D]
out={'facade':0.3, 'walls':walls, 'labels':labels, 'doors':doors}
json.dump(out, open('/home/agent/work/layout.json','w'))
print('walls',len(walls),'labels',len(labels),'doors',len(doors))
