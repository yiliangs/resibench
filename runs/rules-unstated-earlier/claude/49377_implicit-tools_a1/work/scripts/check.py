import json
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
d=json.load(open('/home/agent/work/input.json')); L=json.load(open('/home/agent/work/layout.json'))
O=Polygon(d['outline']); F=L['facade']
band=O.difference(O.buffer(-F,join_style=2))
cores=[]
for co in d['cores']:
    pg=co['polygon']
    cores.append(Polygon(pg['exterior'],pg['holes']) if isinstance(pg,dict) else Polygon(pg))
wl=[]
for w in L['walls']:
    ls=LineString(w['path'])
    if w['thickness']>0: wl.append(ls.buffer(w['thickness']/2,cap_style=2,join_style=2))
    else: wl.append(ls.buffer(0.005,cap_style=2,join_style=2))
WU=unary_union(wl)
C=unary_union(cores)
print('wall∩core area',round(WU.intersection(C).area,4),' band∩core',round(band.intersection(C).area,4))
free=O.difference(unary_union([band,WU,C]))
comps=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
lab={}
for i,l in enumerate(L['labels']):
    p=Point(l['at']); hit=[k for k,g in enumerate(comps) if g.contains(p)]
    if not hit: print('LABEL NOT IN SPACE',l); continue
    if hit[0] in lab: print('DUP LABEL',l, L['labels'][lab[hit[0]]])
    lab[hit[0]]=i
units={}
for k,i in lab.items():
    l=L['labels'][i]; a=comps[k].area
    print(f"{l.get('unit','-')} {l['type']:10s} {a:6.2f}")
    if 'unit' in l and l['type']!='balcony': units[l['unit']]=units.get(l['unit'],0)+a
for k,g in enumerate(comps):
    if k not in lab and g.area>0.3: print('unlabeled',round(g.area,2),g.representative_point())
for p in d['programme']: print('unit',p['unit_index'],p['net_area'],round(units.get(p['unit_index'],0),1))
# doors: find spaces on both sides
def space_at(pt):
    for k,g in enumerate(comps):
        if g.distance(pt)<0.02: yield k
import math
for dr in L['doors']:
    p=Point(dr['at'])
    near=[k for k,g in enumerate(comps) if g.distance(p)<0.25]
    names=[ (L['labels'][lab[k]].get('unit','pub'),L['labels'][lab[k]]['type']) if k in lab else ('?',k) for k in near]
    if len(near)!=2: print('DOOR',dr,names)
print('--- doors')
for dr in L['doors']:
    p=Point(dr['at'])
    near=[k for k,g in enumerate(comps) if g.distance(p)<0.25]
    print(dr['kind'],dr['width'],[ (L['labels'][lab[k]].get('unit','pub'),L['labels'][lab[k]]['type']) if k in lab else ('?',round(comps[k].area,1)) for k in near])
