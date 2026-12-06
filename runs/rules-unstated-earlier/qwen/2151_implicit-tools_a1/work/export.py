import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
import design as D
import layout_engine as E
import geom

def r2(v): return round(float(v)+0.0, 2)

def tw(x, y):
    p = geom.to_world(Point(x, y))
    return [r2(p.x), r2(p.y)]

walls = E.build_walls()
polys = E.compute_rooms(walls)

# map each space to its room polygon (max overlap), label at room representative point
labels = []
used = set()
for s in E.SPACES:
    best=None; ba=0
    for k,p in enumerate(polys):
        a = p.intersection(s['poly']).area
        if a>ba: ba=a; best=k
    if best is None: continue
    rp = polys[best].representative_point()
    lab = {'at': tw(rp.x, rp.y), 'type': s['type']}
    if s['unit'] is not None: lab['unit']=s['unit']
    labels.append(lab)
    used.add(best)

out_walls=[]
for w in walls:
    if w['thickness']<=0: continue
    path=[tw(x,y) for x,y in w['path']]
    # dedupe consecutive identical points
    pp=[path[0]]
    for q in path[1:]:
        if q!=pp[-1]: pp.append(q)
    if len(pp)<2: continue
    out_walls.append({'path':pp,'thickness':r2(w['thickness'])})

out_doors=[{'at':tw(x,y),'width':r2(wd),'kind':kind} for (x,y,wd,kind) in D.DOORS]

obj={'facade':0.3,'walls':out_walls,'labels':labels,'doors':out_doors}
json.dump(obj, open('/home/agent/work/layout.json','w'))
print('walls',len(out_walls),'labels',len(labels),'doors',len(out_doors))
print('unlabeled room polys:', [round(polys[k].area,2) for k in range(len(polys)) if k not in used and polys[k].area>0.3])
