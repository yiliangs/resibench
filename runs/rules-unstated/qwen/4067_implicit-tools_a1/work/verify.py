import json
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

data=json.load(open('/home/agent/work/input.json'))
lay=json.load(open('/home/agent/work/layout.json'))
OUT=Polygon(data['outline'])
F=lay['facade']
INNER=OUT.buffer(-F)
cores=[Polygon(c['polygon']) for c in data['cores']]
bands=[]
maxth=F
for w in lay['walls']:
    th=w['thickness']; maxth=max(maxth,th)
    assert th<=0.45
    if th>0:
        bands.append(LineString(w['path']).buffer(th/2,cap_style=2,join_style=2))
occ=unary_union(bands+[unary_union(cores),OUT.difference(INNER)]).intersection(OUT)
clear=OUT.difference(occ)
comps=[clear] if clear.geom_type=='Polygon' else [g for g in clear.geoms if g.geom_type=='Polygon']
# label assignment
tot={}; bad=[]; comp_unit={}
for lab in lay['labels']:
    p=Point(lab['at']); hit=None
    for i,c in enumerate(comps):
        if c.contains(p): hit=i; break
    if hit is None:
        bad.append(lab); continue
    if hit not in comp_unit:
        comp_unit[hit]=lab.get('unit')
for i,u in comp_unit.items():
    if u is not None:
        tot[u]=tot.get(u,0)+comps[i].area
print('max thickness',maxth)
print('labels not in any clear component:',bad)
for pr in data['programme']:
    u=pr['unit_index']; g=tot.get(u,0)
    print(f"unit {u}: {g:6.2f}/{pr['net_area']} ({100*(g-pr['net_area'])/pr['net_area']:+.1f}%)")
room_area=sum(c.area for c in comps if any(c.contains(Point(l['at'])) for l in lay['labels']))
print(f'coverage {(occ.area+room_area)/OUT.area*100:.2f}%  (outline {OUT.area:.2f})')
# door on-wall check
def dist_to_walls(p):
    best=1e9
    for w in lay['walls']:
        if w['thickness']<=0: continue
        ls=LineString(w['path']); best=min(best,ls.distance(p))
    return best
off=[d for d in lay['doors'] if dist_to_walls(Point(d['at']))>0.06]
print('doors off wall centerline (>0.06):',off)
print('n walls',len(lay['walls']),'labels',len(lay['labels']),'doors',len(lay['doors']))
# coordinate precision
import re
txt=open('/home/agent/work/layout.json').read()
print('has >2dp numbers:', bool(re.search(r'\d+\.\d{3,}',txt)))
