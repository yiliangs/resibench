import json
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union,polygonize
d=json.loads(open('/home/agent/work/prompt.md').read().split('```json')[1].split('```')[0])
o=json.load(open('/home/agent/work/layout.json'))
outline=Polygon(d['outline'])
inner=outline.buffer(-o['facade'],join_style=2)
ws=[]
for w in o['walls']:
    ls=LineString(w['path']); t=w['thickness']
    ws.append(ls.buffer(max(t/2,0.0005),cap_style=2,join_style=2))
cores=[Polygon(c['polygon']) for c in d['cores']]
free=inner.difference(unary_union(ws+cores))
polys=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
ua={};lab=[None]*len(polys)
for l in o['labels']:
    p=Point(l['at']); hit=[i for i,g in enumerate(polys) if g.contains(p)]
    if not hit: print('label in nothing',l); continue
    i=hit[0]
    if lab[i]: print('dup label',l,lab[i])
    lab[i]=l
for i,g in enumerate(polys):
    l=lab[i]
    if l is None:
        if g.area>0.05: print('unlabeled',round(g.area,2),g.representative_point())
        continue
    print(l.get('unit'),l['type'],round(g.area,2))
    ua[l.get('unit')]=ua.get(l.get('unit'),0)+g.area
print({k:round(v,1) for k,v in ua.items()})
for c in cores:
    for i,g in enumerate(polys):
        if lab[i] and g.distance(c)<0.01: print('touch core',lab[i]['type'],lab[i].get('unit'))
# doors: find wall containing
for dd in o['doors']:
    p=Point(dd['at']); 
    if not any(w.buffer(0.01).contains(p) for w in ws): print('door not in wall',dd)


import math
def space_at(p):
    for i,g in enumerate(polys):
        if g.contains(p): return i
adj={}
for dd in o['doors']:
    p=Point(dd['at']); best=None
    for w in o['walls']:
        ls=LineString(w['path'])
        if ls.distance(p)<0.02 and w['thickness']>0: best=w;break
    if not best: print('door no wall',dd);continue
    ls=LineString(best['path']); pr=ls.project(p); a=ls.interpolate(max(pr-0.05,0)); b=ls.interpolate(min(pr+0.05,ls.length))
    dx,dy=b.x-a.x,b.y-a.y; n=math.hypot(dx,dy); nx,ny=-dy/n,dx/n; off=best['thickness']/2+0.08
    s1=space_at(Point(p.x+nx*off,p.y+ny*off)); s2=space_at(Point(p.x-nx*off,p.y-ny*off))
    l1=lab[s1] if s1 is not None else None; l2=lab[s2] if s2 is not None else None
    f=lambda l:(l['type'],l.get('unit')) if l else None
    # door span check: both ends within shared edge
    for e in (-dd['width']/2,dd['width']/2):
        q=ls.interpolate(pr+e)
        for sgn in (1,-1):
            if space_at(Point(q.x+sgn*nx*off,q.y+sgn*ny*off)) not in (s1,s2): print('door overhangs',dd,f(l1),f(l2))
    print(dd['kind'],f(l1),'<->',f(l2))
    adj.setdefault(s1,set()).add(s2); adj.setdefault(s2,set()).add(s1)
# zero walls open adjacency
for i,g in enumerate(polys):
    for j,h in enumerate(polys):
        if i<j and lab[i] and lab[j] and g.distance(h)<0.01 and lab[i].get('unit')==lab[j].get('unit'):
            adj.setdefault(i,set()).add(j); adj.setdefault(j,set()).add(i)
pub=[i for i in range(len(polys)) if lab[i] and lab[i]['type']=='corridor' and 'unit' not in lab[i]]
seen=set(pub); st=list(pub)
while st:
    i=st.pop()
    for j in adj.get(i,()):
        if j is not None and j not in seen: seen.add(j); st.append(j)
for i in range(len(polys)):
    if lab[i] and i not in seen: print('UNREACHABLE',lab[i])
