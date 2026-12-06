import json, numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
L=json.load(open('layout.json')); d=json.load(open('input.json'))
O=Polygon(d['outline']); inner=O.buffer(-L['facade'],join_style=2)
cores=[Polygon(c['polygon']) for c in d['cores']]
sol=[(LineString(w['path']),w['thickness']) for w in L['walls']]
free=inner.difference(unary_union([l.buffer(t/2,cap_style=2,join_style=2) if t>0 else l.buffer(0.001,cap_style=2) for l,t in sol]+cores))
polys=list(free.geoms)
lab={}
for l in L['labels']:
    for i,g in enumerate(polys):
        if g.contains(Point(l['at'])): lab[i]=f"{l['type']}{l.get('unit','')}"
def where(p):
    for i,g in enumerate(polys):
        if g.distance(p)<1e-6: return lab.get(i,'?')
    for c,cc in zip(cores,d['cores']):
        if c.distance(p)<0.03: return cc['type']
    return 'none'
for dd in L['doors']:
    p=Point(dd['at'])
    l,t=min(sol,key=lambda s:s[0].distance(p))
    # direction
    s=l.project(p); a=np.array(l.interpolate(max(s-0.01,0)).coords[0]); b=np.array(l.interpolate(s+0.01).coords[0])
    v=(b-a)/np.linalg.norm(b-a); n=np.array([-v[1],v[0]])
    q=np.array(dd['at'])
    print(dd['kind'],where(Point(q+n*(t/2+0.08))),'<->',where(Point(q-n*(t/2+0.08))))
