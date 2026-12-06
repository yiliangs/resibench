import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize
from model import OUT, CORE_U, FAC, band

Lay = json.load(open('/home/agent/work/dev/layout_draft.json'))
W = Lay['walls']; LAB = Lay['labels']; DR = Lay['doors']

fb = OUT.difference(OUT.buffer(-FAC))
obs = unary_union([fb, CORE_U] + [band(w['path'], w['thickness']) for w in W])
free = OUT.difference(obs)
polys = [p for p in polygonize(unary_union([OUT.boundary, free.boundary])) if p.area > 0.05]
faces = [p for p in polys if free.contains(p.representative_point())]

# match labels
assign = {}
unlabelled = []
for p in faces:
    hit = None
    for i, l in enumerate(LAB):
        if p.contains(Point(l['at'])):
            hit = i; break
    if hit is None:
        unlabelled.append(p)
    else:
        assign.setdefault(hit, []).append(p)

print('faces', len(faces), 'labels', len(LAB))
multi = {i: len(v) for i, v in assign.items() if len(v) > 1}
print('labels covering >1 face:', multi)
missing = [i for i in range(len(LAB)) if i not in assign]
print('labels matching no face:', missing)
for i in missing:
    print('  ', LAB[i])
print('unlabelled area', round(sum(p.area for p in unlabelled), 1))
for p in unlabelled:
    if p.area > 1: print('   void', round(p.area,1), round(p.centroid.x,1), round(p.centroid.y,1))

nets = {}
for i, ps in assign.items():
    l = LAB[i]
    if 'unit' in l:
        nets[l['unit']] = nets.get(l['unit'], 0) + sum(p.area for p in ps)
T = {0:82,1:106,2:82,3:104,4:100,5:99}
for k in sorted(T):
    n = nets.get(k, 0)
    print('unit', k, 'net', round(n,1), 'target', T[k], 'dev%', round(100*(n-T[k])/T[k],1))
print('sum net', round(sum(nets.values()),1))

covered = unary_union([obs] + faces)
print('coverage %', round(100*covered.area/OUT.area, 2))

# door on wall check
for d in DR:
    pt = Point(d['at'])
    on = [w for w in W if band(w['path'], max(w['thickness'],0.02)).distance(pt) < 0.06]
    if not on:
        print('door not on wall:', d)
# thickness limits
print('max thickness', max([w['thickness'] for w in W] + [FAC]))
