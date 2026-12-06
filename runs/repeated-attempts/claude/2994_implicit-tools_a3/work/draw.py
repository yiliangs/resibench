import json,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from shapely.geometry import LineString,Polygon
d=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0]); o=json.load(open('layout.json'))
f,a=plt.subplots(figsize=(18,10)); P=Polygon(d['outline']); a.plot(*P.exterior.xy,'k'); a.plot(*P.buffer(-o['facade'],join_style=2).exterior.xy,'k')
for c in d['cores']: a.fill(*Polygon(c['polygon']).exterior.xy,color='gray')
for w in o['walls']:
    g=LineString(w['path']).buffer(max(w['thickness'],0.02)/2,cap_style=2,join_style=2); a.fill(*g.exterior.xy,color='b' if w['thickness'] else 'r')
for l in o['labels']: a.text(*l['at'],l['type'][:4]+str(l.get('unit','')),fontsize=8)
for dd in o['doors']: a.plot(*dd['at'],'go' if dd['kind']=='room' else 'r^')
a.set_aspect('equal'); plt.savefig('p.png',dpi=80)
