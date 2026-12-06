import json
from shapely.geometry import Polygon, LineString, Point, shape
from shapely.ops import unary_union
from geo import OUT, CORES, DATA

L=json.load(open('/home/agent/work/layout.json'))
fac=L['facade']
outline=OUT
inner=outline.buffer(-fac)
facband=outline.difference(inner)
walls=[LineString(w['path']).buffer(w['thickness']/2,cap_style=2) for w in L['walls']]
WU=unary_union(walls)
cores=unary_union(CORES)
free=inner.difference(WU).difference(cores)
comps=[g for g in (free.geoms if free.geom_type=='MultiPolygon' else [free]) if g.area>0.15]
# assign labels
net={}; unmatched=[]; lab=[]
for lb in L['labels']:
    p=Point(lb['at']); lab.append((p,lb['type'],lb.get('unit')))
# label clear of walls?
badlabel=[lb['at'] for lb in L['labels'] if WU.contains(Point(lb['at'])) or facband.contains(Point(lb['at'])) or cores.contains(Point(lb['at']))]
for g in comps:
    f=None
    for p,t,u in lab:
        if g.contains(p): f=(t,u);break
    if f is None: unmatched.append(round(g.area,2));continue
    t,u=f
    if u is not None: net[u]=net.get(u,0)+g.area
labeled=sum(g.area for g in comps if any(g.contains(p) for p,_,_ in lab))
cov=(labeled+WU.intersection(outline).area+facband.area+cores.area)/outline.area
print('NET',{k:round(v,1) for k,v in sorted(net.items())},'targets',{p['unit_index']:p['net_area'] for p in DATA['programme']})
print('unmatched',unmatched)
print('bad labels (in wall/facade/core)',badlabel)
print('COVERAGE incl facade %',round(cov*100,2))
# door on wall check
baddoor=[]
for d in L['doors']:
    p=Point(d['at'])
    if not any(LineString(w['path']).distance(p)<0.02 for w in L['walls']): baddoor.append(d['at'])
print('doors not on wall centreline',baddoor)
print('counts walls/labels/doors',len(L['walls']),len(L['labels']),len(L['doors']))
print('max wall thickness',max(w['thickness'] for w in L['walls']),'facade',fac)
# coordinate decimals check
import re
mx=0
for w in L['walls']:
    for x,y in w['path']: mx=max(mx,len(str(x).split('.')[-1]) if '.' in str(x) else 0,len(str(y).split('.')[-1]) if '.' in str(y) else 0)
print('max decimals',mx)
