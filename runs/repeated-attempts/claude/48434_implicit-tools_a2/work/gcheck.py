import json,re
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
d=json.loads(re.search(r'```json\n(.*?)\n```',open('prompt.md').read(),re.S).group(1))
o=json.load(open('layout.json'))
L=Polygon(d['outline']); I=L.buffer(-o['facade'],join_style=2)
cores=[Polygon(c['polygon']) for c in d['cores']]
wb=unary_union([LineString(w['path']).buffer(max(w['thickness'],0.01)/2,cap_style=3,join_style=2) for w in o['walls']])
free=I.difference(wb).difference(unary_union(cores))
comps=list(free.geoms)
units={}
for l in o['labels']:
    h=[c for c in comps if c.contains(Point(l['at']))]
    assert len(h)==1,l
    u=l.get('unit')
    if l['type']!='balcony': units[u]=units.get(u,0)+h[0].area
    for c,cd in zip(cores,d['cores']):
        if h[0].distance(c)<0.02: print('touches core',l['type'],u,cd['type'])
print({k:round(v,1) for k,v in units.items()})
for c in comps:
    if not any(c.contains(Point(l['at'])) for l in o['labels']) and c.area>0.05: print('unl',c.area)
print(len(o['walls']),len(o['labels']),len(o['doors']))
