import json
from shapely.geometry import Polygon, LineString, Point, shape
from shapely.ops import unary_union, polygonize

data=json.load(open('/home/agent/work/input.json'))
out=json.load(open('/home/agent/work/layout.json'))
outline=Polygon(data['outline']); PLATE=outline.area
FAC=out['facade']
cores=[Polygon(c['polygon']['exterior'],c['polygon'].get('holes',[])) if isinstance(c['polygon'],dict) else Polygon(c['polygon']) for c in data['cores']]

# format checks
assert FAC<=0.45
for w in out['walls']:
    assert w['thickness']<=0.45, w
    for p in w['path']:
        assert all(round(c,2)==c for c in p), p
for l in out['labels']:
    assert all(round(c,2)==c for c in l['at'])
for d in out['doors']:
    assert all(round(c,2)==c for c in d['at'])
print('format OK; facade',FAC,'walls',len(out['walls']),'labels',len(out['labels']),'doors',len(out['doors']))

facade_band=outline.difference(outline.buffer(-FAC))
solid=[facade_band]+cores
zero=[]
for w in out['walls']:
    ls=LineString(w['path'])
    if w['thickness']<=0: zero.append(ls)
    else: solid.append(ls.buffer(w['thickness']/2,cap_style=2,join_style=2))
solid=unary_union(solid)
lines=[solid.boundary,outline.boundary]+zero
cells=list(polygonize(unary_union(lines)))
regions=[]
for c in cells:
    if not outline.contains(c.representative_point()): continue
    if c.intersection(solid).area>1e-6: continue
    regions.append(c)

nets={0:0.0,1:0.0}; unl=0.0; rep=[]
labelpts=[(Point(l['at']),l['type'],l.get('unit')) for l in out['labels']]
for reg in regions:
    if reg.area<1e-6: continue
    hit=None
    for pt,t,un in labelpts:
        if reg.contains(pt): hit=(t,un); break
    if hit is None:
        unl+=reg.area
        if reg.area>0.15: rep.append(('UNLAB',round(reg.area,3)))
    else:
        t,un=hit; rep.append((t,un,round(reg.area,2)))
        if un is not None and t!='balcony': nets[un]+=reg.area
for r in sorted(rep,key=lambda x:(str(x[1]),str(x[0]))): print(r)
print('NET unit0 %.2f (target 92)  unit1 %.2f (target 78)'%(nets[0],nets[1]))
print('coverage %.2f%% (unlabeled %.2f m2)'%((PLATE-unl)/PLATE*100,unl))

# room counts
from collections import Counter
c0=Counter(); c1=Counter()
for r in rep:
    if r[0]=='UNLAB': continue
    t,un,a=r
    if un==0: c0[t]+=1
    if un==1: c1[t]+=1
def rooms(c): return c['living']+c['bedroom']+0.5*c['kitchen']
print('unit0 rooms',rooms(c0),'(target 5.5) counts',dict(c0))
print('unit1 rooms',rooms(c1),'(target 4.5) counts',dict(c1))

# doors on wall centreline & connect two spaces
wallsegs=[(LineString(w['path']),w['thickness']) for w in out['walls'] if w['thickness']>0]
for d in out['doors']:
    p=Point(d['at'])
    on=any(ls.distance(p)<0.02 for ls,t in wallsegs)
    if not on: print('DOOR OFF WALL',d)
# entrance doors per unit
ent=[d for d in out['doors'] if d['kind']=='entrance']
print('entrance doors',len(ent))
# labels clear of walls
for pt,t,un in labelpts:
    if solid.contains(pt): print('LABEL IN SOLID',t,un,pt)
print('checks done')
