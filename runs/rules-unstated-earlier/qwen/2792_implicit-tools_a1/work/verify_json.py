import json
from shapely.geometry import Polygon, LineString, Point, MultiLineString
from shapely.ops import unary_union, split
from geom import INPUT, OUTLINE, CORES

d = json.load(open('/home/agent/work/layout.json'))
outline = Polygon(OUTLINE)
FAC = d['facade']
inner = outline.buffer(-FAC, join_style=2)

def corepoly(c):
    p=c['polygon']
    if isinstance(p,dict):
        return Polygon(p['exterior'], p.get('holes',[]))
    return Polygon(p)
cores=[corepoly(c) for c in CORES]

bands=[]; wallinfo=[]
for w in d['walls']:
    th=w['thickness']
    if th<=0: continue
    lr=LineString(w['path'])
    bands.append(lr.buffer(th/2, cap_style=2, join_style=2))
    wallinfo.append((w['path'],th,lr))
free=inner.difference(unary_union(bands+cores))
zeros=[LineString(w['path']) for w in d['walls'] if w['thickness']==0]
polys=[g for g in (free.geoms if free.geom_type=='MultiPolygon' else [free])]
if zeros:
    ml=MultiLineString(zeros); new=[]
    for pp in polys:
        try: new.extend(list(split(pp,ml).geoms))
        except Exception: new.append(pp)
    polys=new
polys=[p for p in polys if p.area>=0.05]

def label_of(pp):
    for l in d['labels']:
        if pp.contains(Point(l['at'])):
            return (l['type'], l.get('unit'))
    return None

net={u:0.0 for u in range(4)}
rooms={}
unl=[]
for pp in polys:
    lab=label_of(pp)
    if lab is None:
        unl.append(round(pp.area,3)); continue
    rooms.setdefault(lab,[]).append(pp)
    if lab[0]!='balcony' and lab[1] is not None:
        net[lab[1]]+=pp.area
print('NET (target 83):', {u:round(net[u],2) for u in net})
print('unlabelled:', sorted(unl,reverse=True))
# room count check
for u in range(4):
    types=[t for (t,uu) in rooms if uu==u]
    from collections import Counter
    print('unit',u, dict(Counter(types)))
# label-clear check: every label inside some poly
miss=[l for l in d['labels'] if not any(pp.contains(Point(l['at'])) for pp in polys)]
print('labels not in any space:', miss)
# door on-wall check
bad=[]
for dr in d['doors']:
    pt=Point(dr['at'])
    ok=any(lr.distance(pt)<th/2+0.02 for _,th,lr in wallinfo)
    if not ok: bad.append(dr)
print('doors not on a wall:', bad)
