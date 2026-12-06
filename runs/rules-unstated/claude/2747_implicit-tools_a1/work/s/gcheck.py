import json
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
d=json.load(open('inp.json')); o=json.load(open('/home/agent/work/layout.json'))
OUT=Polygon(d['outline']); cores=unary_union([Polygon(c['polygon']) for c in d['cores']])
def wg(w):
    ls=LineString(w['path'])
    return ls.buffer(0.003,cap_style=2) if w['thickness']==0 else ls.buffer(w['thickness']/2,cap_style=2,join_style=2,mitre_limit=5)
inner=OUT.buffer(-o['facade'],join_style=2)
wu=unary_union([wg(w) for w in o['walls']])
free=inner.difference(wu).difference(cores)
comps=list(free.geoms)
ua={}; used=set()
for l in o['labels']:
    hit=[i for i,c in enumerate(comps) if c.contains(Point(l['at']))]
    assert len(hit)==1,l
    assert hit[0] not in used; used.add(hit[0])
    ua[l.get('unit')]=ua.get(l.get('unit'),0)+comps[hit[0]].area
    # touching core?
    if comps[hit[0]].buffer(0.005).intersects(cores): print('TOUCHES CORE',l)
for u in sorted(ua): print(u,round(ua[u],1),[p['net_area'] for p in d['programme'] if p['unit_index']==u])
unl=sum(c.area for i,c in enumerate(comps) if i not in used)
print('unlabelled',round(unl,2),'coverage',round(1-unl/OUT.area,4))
print('max thickness',max(w['thickness'] for w in o['walls']))
