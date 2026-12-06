import json
import numpy as np
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union, polygonize
import re
txt=open('/home/agent/work/prompt.md').read()
data=json.loads(re.search(r'```json\n(.*?)\n```',txt,re.S).group(1))
outline=Polygon(data['outline'])
L=json.load(open('/home/agent/work/layout.json'))
FAC=L['facade']
coreU=unary_union([Polygon(c['polygon']) for c in data['cores']])
inner=outline.buffer(-FAC,join_style=2)
free=inner.difference(coreU)
for w in L['walls']:
    if w['thickness']>0:
        free=free.difference(LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2))
lines=[free.boundary]+[LineString(w['path']) for w in L['walls']]
faces=list(polygonize(unary_union(lines)))
comps=[f for f in faces if free.covers(f.representative_point()) and f.area>0.05]
print('ncomps',len(comps))
lab={}
for l in L['labels']:
    pt=Point(l['at'])
    for i,c in enumerate(comps):
        if c.covers(pt): lab[i]=l; break
for i,c in enumerate(comps):
    l=lab.get(i)
    print(i,round(c.area,1),(l['type'],l.get('unit')) if l else 'UNLABELED', [round(c.centroid.x,1),round(c.centroid.y,1)])
