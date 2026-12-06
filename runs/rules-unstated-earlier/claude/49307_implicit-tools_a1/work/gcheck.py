import json
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union,split
d=json.loads(open('/home/agent/work/prompt.md').read().split('```json')[1].split('```')[0])
o=json.load(open('/home/agent/work/layout.json'))
OL=Polygon(d['outline']); cores=[Polygon(c['polygon']['exterior']) for c in d['cores']]
inner=OL.buffer(-o['facade'],join_style=2)
wb=unary_union([LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2) for w in o['walls'] if w['thickness']>0])
print('wall-core overlap',[round(wb.intersection(c).area,3) for c in cores])
free=inner.difference(wb).difference(unary_union(cores))
parts=list(free.geoms)
for w in o['walls']:
    if w['thickness']==0:
        z=LineString(w['path']); parts=[q for g in parts for q in split(g,z).geoms]
res={}
for l in o['labels']:
    h=[g for g in parts if g.contains(Point(l['at']))]
    res.setdefault(l.get('unit'),[]).append((l['type'],round(h[0].area,1) if h else None))
for u,v in res.items(): print(u, round(sum(a for t,a in v if t!='balcony'),1), v)
print(len(o['walls']),len(o['labels']),len(o['doors']))
for l in o['labels']:
    h=[g for g in parts if g.contains(Point(l['at']))][0]
    for c in cores:
        if h.distance(c)<0.02 and l.get('unit') is not None: print('touch core',l)
