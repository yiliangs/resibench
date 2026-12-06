import json
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize

data=json.load(open('/home/agent/work/input.json'))
out=json.load(open('/home/agent/work/layout.json'))
outline=Polygon(data['outline']); FAC=out['facade']
cores=[Polygon(c['polygon']['exterior'],c['polygon'].get('holes',[])) for c in data['cores']]
facade_band=outline.difference(outline.buffer(-FAC))
solid=[facade_band]+cores
zero=[]
wallsegs=[]
for w in out['walls']:
    ls=LineString(w['path'])
    if w['thickness']<=0: zero.append(ls)
    else:
        solid.append(ls.buffer(w['thickness']/2,cap_style=2,join_style=2))
        wallsegs.append((ls,w['thickness']))
solid=unary_union(solid)

# subtract door openings
for d in out['doors']:
    p=Point(d['at']); best=None;bd=1e9
    for ls,t in wallsegs:
        dd=ls.distance(p)
        if dd<bd: bd=dd;best=(ls,t)
    ls,t=best
    # direction of wall at nearest point
    np_=ls.interpolate(ls.project(p))
    eps=0.05
    a=ls.interpolate(max(0,ls.project(p)-eps)); b=ls.interpolate(min(ls.length,ls.project(p)+eps))
    dirv=np.array([b.x-a.x,b.y-a.y]); dirv=dirv/np.linalg.norm(dirv)
    c=np.array([p.x,p.y]); h=d['width']/2
    p1=c-dirv*h; p2=c+dirv*h
    opening=LineString([p1,p2]).buffer(t/2+0.02,cap_style=2)
    solid=solid.difference(opening)

lines=[solid.boundary,outline.boundary]+zero
cells=list(polygonize(unary_union(lines)))
regions=[]
for c in cells:
    if not outline.contains(c.representative_point()): continue
    if c.intersection(solid).area>1e-6: continue
    regions.append(c)
# label regions
labelpts=[(Point(l['at']),l['type'],l.get('unit')) for l in out['labels']]
def label_of(reg):
    for pt,t,un in labelpts:
        if reg.contains(pt): return (t,un)
    return None
# build adjacency via shared boundary (touching) after doors opened
from shapely.ops import unary_union as uu
n=len(regions)
adj={i:set() for i in range(n)}
for i in range(n):
    for j in range(i+1,n):
        if regions[i].touches(regions[j]) or regions[i].intersection(regions[j]).length>0.05:
            adj[i].add(j); adj[j].add(i)
# connected components
seen=set(); comps=[]
for i in range(n):
    if i in seen: continue
    stack=[i]; comp=set()
    while stack:
        x=stack.pop()
        if x in comp: continue
        comp.add(x); seen.add(x)
        stack.extend(adj[x]-comp)
    comps.append(comp)
print('components after opening doors:')
for comp in comps:
    labs=[label_of(regions[i]) for i in comp]
    area=sum(regions[i].area for i in comp)
    print('  area %.1f'%area, labs)
# check: each unit's rooms in one component, and that component also touches public corridor
pub=[i for i in range(n) if label_of(regions[i])==('corridor',None)]
for un in (0,1):
    ids=[i for i in range(n) if label_of(regions[i]) and label_of(regions[i])[1]==un]
    compids=set()
    for comp in comps:
        if comp & set(ids): compids|=comp
    # all unit rooms should be in a single component
    containing=[comp for comp in comps if comp & set(ids)]
    ok = len(containing)==1 and set(ids)<=containing[0]
    print('unit',un,'all rooms connected:',ok, 'num components touching unit:',len(containing))
