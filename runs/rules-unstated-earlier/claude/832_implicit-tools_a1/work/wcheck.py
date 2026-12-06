from base import *
L=json.load(open('layout.json'))
F=L['facade']
band=OUT.difference(OUT.buffer(-F,join_style=2))
wg=[LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2) for w in L['walls'] if w['thickness']>0]
solid=unary_union([band]+wg+CORES)
free=OUT.difference(solid)
zl=[LineString(w['path']) for w in L['walls'] if w['thickness']==0]
free=free.difference(unary_union([z.buffer(0.002,cap_style=2) for z in zl]))
polys=[q for q in free.geoms if q.area>0.005]
used={}
from collections import defaultdict
tot=defaultdict(float)
for lb in L['labels']:
    h=[i for i,q in enumerate(polys) if q.contains(Point(lb['at']))]
    assert len(h)==1,lb
    assert h[0] not in used,lb
    used[h[0]]=lb; tot[lb.get('unit')]+=polys[h[0]].area
for i,q in enumerate(polys):
    if i not in used: print('unlabeled',q.area)
print({k:round(v,1) for k,v in tot.items()})
# walls overlapping cores?
for w in L['walls']:
    if w['thickness']>0:
        g=LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2)
        for cc in CORES:
            if g.intersection(cc).area>1e-4: print('wall overlaps core',w, g.intersection(cc).area)
# unit-core contact
for i,lb in used.items():
    if lb.get('unit') is not None:
        for cc in CORES:
            if polys[i].distance(cc)<0.01: print('unit touches core',lb)
print(len(L['walls']),len(L['labels']),len(L['doors']))
