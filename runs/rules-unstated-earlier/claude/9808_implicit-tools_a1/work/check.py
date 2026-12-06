import json
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
d=json.load(open('in.json')); o=json.load(open('layout.json'))
out=Polygon(d['outline']); inner=out.buffer(-o['facade'],join_style=2)
cores=[Polygon(k['polygon']) for k in d['cores']]
wb=[]
for w in o['walls']:
    t=max(w['thickness'],0.01)
    wb.append(LineString(w['path']).buffer(t/2,cap_style=2,join_style=2))
walls=unary_union(wb)
for i,k in enumerate(cores):
    a=k.intersection(walls).area
    if a>1e-4: print('wall overlaps core',i,a)
free=inner.difference(walls).difference(unary_union(cores))
polys=list(free.geoms) if hasattr(free,'geoms') else [free]
spaces=[]
for p in polys:
    ls=[l for l in o['labels'] if p.contains(Point(l['at']))]
    if len(ls)!=1:
        if p.area>0.3 or ls: print('space area %.2f labels %s'%(p.area,[ (l['type'],l.get('unit')) for l in ls]), p.representative_point())
        continue
    spaces.append((ls[0],p))
for l in o['labels']:
    if not any(p.contains(Point(l['at'])) for p in polys): print('label in wall',l)
tot={}
for l,p in spaces:
    k=l.get('unit','pub'); tot[k]=tot.get(k,0)+p.area
    print(k,l['type'],round(p.area,2))
for pr in d['programme']: print('unit',pr['unit_index'],'target',pr['net_area'],'got',round(tot.get(pr['unit_index'],0),1))
print('public',round(tot.get('pub',0),1))
# door connectivity
import itertools
for dr in o['doors']:
    pt=Point(dr['at']); near=[(l.get('unit','pub'),l['type']) for l,p in spaces if p.distance(pt)<0.2]
    if len(near)!=2: print('door',dr,near)
# connectivity
from shapely.geometry import LineString
n=len(spaces); adj={i:set() for i in range(n)}
def near(pt,r=0.2): return [i for i,(l,p) in enumerate(spaces) if p.distance(pt)<r]
for dr in o['doors']:
    ids=near(Point(dr['at']))
    if len(ids)==2: adj[ids[0]].add(ids[1]); adj[ids[1]].add(ids[0])
for w in o['walls']:
    if w['thickness']==0:
        ln=LineString(w['path'])
        ids=[i for i,(l,p) in enumerate(spaces) if p.buffer(0.02).intersection(ln).length>0.3]
        for a in ids:
            for b in ids:
                if a!=b and spaces[a][1].buffer(0.03).intersection(spaces[b][1].buffer(0.03)).area>0.01: adj[a].add(b)
pub=[i for i,(l,p) in enumerate(spaces) if 'unit' not in l]
seen=set(pub); st=list(pub)
while st:
    a=st.pop()
    for b in adj[a]:
        if b not in seen: seen.add(b); st.append(b)
for i,(l,p) in enumerate(spaces):
    if i not in seen: print('unreachable',l)
    if 'unit' in l:
        units={spaces[j][0].get('unit','pub') for j in adj[i]}
        if units-{l['unit']} and l['type']!='corridor': print('room links other unit',l)
outer=Polygon(d['outline']).exterior
for l,p in spaces:
    if l['type'] in('living','bedroom','kitchen'):
        fl=p.buffer(0.35).intersection(outer).length
        if fl<1.5: print('no/short facade',l['type'],l.get('unit'),round(fl,2))
