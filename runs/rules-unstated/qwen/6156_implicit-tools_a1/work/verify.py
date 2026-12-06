import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize
from collections import defaultdict

d=json.load(open('/home/agent/work/input.json'))
L=json.load(open('/home/agent/work/layout.json'))
OUT=Polygon(d['outline']); F=L['facade']
INNER=OUT.buffer(-F)
CORES=[Polygon(c['polygon']) for c in d['cores']]
wp=[]; zl=[]
for w in L['walls']:
    ls=LineString(w['path'])
    if w['thickness']>0: wp.append(ls.buffer(w['thickness']/2,cap_style=2,join_style=2))
    else: zl.append(ls)
wallU=unary_union(wp) if wp else Polygon()
coreU=unary_union(CORES)
# regions
lines=[INNER.boundary]+[g.boundary for g in wp]+zl+[c.boundary for c in CORES]
regions=list(polygonize(unary_union(lines)))
rooms=[]
for g in regions:
    if not INNER.contains(g.representative_point()): continue
    if wallU.contains(g.representative_point()): continue
    if coreU.contains(g.representative_point()): continue
    rooms.append(g)
# assign labels
lab=L['labels']
assign=[]
for g in rooms:
    hit=None
    for l in lab:
        if g.contains(Point(l['at'])): hit=l;break
    assign.append((g,hit))
unlabeled=[g for g,h in assign if h is None]
print('regions',len(rooms),'unlabeled',len(unlabeled),'unlabeled area',round(sum(g.area for g in unlabeled),2))
net=defaultdict(float); cnt=defaultdict(lambda:defaultdict(int))
for g,h in assign:
    if h is None: continue
    u=h.get('unit'); t=h['type']
    if u is not None:
        cnt[u][t]+=1
        if t!='balcony': net[u]+=g.area
print('NET', {k:round(v,2) for k,v in net.items()})
for u in sorted(cnt): print('unit',u,dict(cnt[u]))
# coverage
covered=unary_union([g for g,h in assign if h is not None]+[wallU,OUT.difference(INNER),coreU])
print('coverage %',round(covered.area/OUT.area*100,2))
# labels clear of walls
bad=[l for l in lab if wallU.distance(Point(l['at']))<0.01 or OUT.difference(INNER).contains(Point(l['at']))]
print('labels in wall',len(bad))
# doors on walls
for dr in L['doors']:
    p=Point(dr['at'])
    on=wallU.distance(p)<0.06
    if not on: print('door not on wall',dr)
# max thickness
print('max wall',max(w['thickness'] for w in L['walls']),'facade',F)
# targets
for pr in d['programme']:
    u=pr['unit_index']; print('unit',u,'net',round(net[u],1),'target',pr['net_area'],'dev%',round((net[u]-pr['net_area'])/pr['net_area']*100,1))
