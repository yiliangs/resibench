import json
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
from collections import defaultdict
inp=json.load(open('/home/agent/work/input.json'))
L=json.load(open('/home/agent/work/layout.json'))
O=Polygon(inp['outline'])
inner=O.buffer(-L['facade'],join_style=2)
wb=[]
for w in L['walls']:
    t=max(w['thickness'],0.01)
    wb.append(LineString(w['path']).buffer(t/2,cap_style=2,join_style=2))
WU=unary_union(wb)
cores=[Polygon(c['polygon']) for c in inp['cores']]
for c,ci in zip(cores,inp['cores']):
    if ci['type']=='shaft':
        print('shaft covered by walls+band:', round(c.difference(WU).difference(O.difference(inner)).area,4))
free=inner.difference(WU).difference(unary_union(cores))
spaces=list(free.geoms) if hasattr(free,'geoms') else [free]
spaces=[s for s in spaces if s.area>0.05]
used=set();unit_area=defaultdict(float)
for lab in L['labels']:
    p=Point(lab['at']); hit=[i for i,s in enumerate(spaces) if s.contains(p)]
    if not hit: print('LABEL MISS',lab); continue
    i=hit[0]
    if i in used: print('DUP label',lab)
    used.add(i)
    s=spaces[i]
    print(lab.get('unit','-'),lab['type'],round(s.area,2),'bbox',[round(v,1) for v in s.bounds])
    if lab['type']!='balcony' and 'unit' in lab: unit_area[lab['unit']]+=s.area
for i,s in enumerate(spaces):
    if i not in used: print('UNLABELLED',round(s.area,3),[round(v,2) for v in s.bounds])
print({k:round(v,1) for k,v in unit_area.items()})
# doors: which spaces on both sides
for dd in L['doors']:
    p=Point(dd['at'])
    near=[i for i,s in enumerate(spaces) if s.distance(p)<0.2]
    print('door',dd['kind'],dd['at'],near)
