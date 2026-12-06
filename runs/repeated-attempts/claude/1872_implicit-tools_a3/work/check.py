import json, sys
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize
from tr import d, toL
L=json.load(open(sys.argv[1] if len(sys.argv)>1 else 'layout.json'))
outline=Polygon(d['outline'])
inner=outline.buffer(-L['facade'],join_style=2)
cores=[Polygon(c['polygon']) for c in d['cores']]
bands=[];zero=[]
for w in L['walls']:
    ls=LineString(w['path'])
    if w['thickness']>0: bands.append(ls.buffer(w['thickness']/2,cap_style=2,join_style=2))
    else: zero.append(ls)
wallu=unary_union(bands)
free=inner.difference(wallu).difference(unary_union(cores))
faces=list(polygonize(unary_union([free.boundary]+zero)))
faces=[f for f in faces if free.contains(f.representative_point())]
# overlap of walls with cores
for i,c in enumerate(cores):
    ov=c.intersection(wallu).area
    if ov>0.01: print('wall overlaps core',i,round(ov,3))
lab={}
for l in L['labels']:
    p=Point(l['at']); hit=[i for i,f in enumerate(faces) if f.contains(p)]
    if not hit: print('label in no face',l,toL(l['at'])); continue
    if hit[0] in lab: print('dup label',l,lab[hit[0]])
    lab[hit[0]]=l
units={}
for i,f in enumerate(faces):
    if i not in lab:
        if f.area>0.5: print('unlabeled face',round(f.area,2),[toL(p) for p in f.representative_point().coords])
        continue
    l=lab[i]; u=l.get('unit','pub')
    units.setdefault(u,[]).append((l['type'],round(f.area,1)))
prog={p['unit_index']:p for p in d['programme']}
for u in sorted(units,key=str):
    tot=sum(a for t,a in units[u])
    print(u, prog.get(u,{}).get('net_area'), round(tot,1), units[u])
# doors: find spaces on both sides
def space_at(pt):
    p=Point(pt)
    for i,f in enumerate(faces):
        if f.distance(p)<1e-6 and i in lab: return lab[i].get('unit','pub'),lab[i]['type']
    for i,c in enumerate(cores):
        if c.distance(p)<1e-6: return 'core',d['cores'][i]['type']
    return None
import math
for dr in L['doors']:
    p=Point(dr['at'])
    # find wall containing
    best=None
    for w in L['walls']:
        if w['thickness']==0: continue
        ls=LineString(w['path'])
        dd=ls.distance(p)
        if dd<=w['thickness']/2+1e-6 and (best is None or dd<best[0]): best=(dd,w,ls)
    if not best: print('door not in wall',dr,toL(dr['at'])); continue
    _,w,ls=best
    s=ls.project(p); a=ls.interpolate(max(s-0.01,0)); b=ls.interpolate(min(s+0.01,ls.length))
    tx,ty=b.x-a.x,b.y-a.y; n=math.hypot(tx,ty); nx,ny=-ty/n,tx/n
    sides=[]
    for sg in (1,-1):
        found=None
        for k in range(1,40):
            q=(p.x+sg*nx*k*0.02,p.y+sg*ny*k*0.02)
            r=space_at(q)
            if r: found=r;break
            if Point(q).within(wallu) or not inner.contains(Point(q)): continue
        sides.append(found)
    print(dr['kind'],toL(dr['at']),sides)

# connectivity
import itertools
G={i:set() for i in lab}
for i,j in itertools.combinations(lab,2):
    if faces[i].intersection(faces[j]).length>0.3: G[i].add(j);G[j].add(i)
ent=set()
for dr in L['doors']:
    p=Point(dr['at']).buffer(0.2)
    hit=[i for i in lab if faces[i].intersects(p)]
    if dr['kind']=='entrance': ent|=set(hit)
    for i,j in itertools.combinations(hit,2): G[i].add(j);G[j].add(i)
seen=set(ent);st=list(ent)
while st:
    x=st.pop()
    for y in G[x]:
        if y not in seen: seen.add(y);st.append(y)
for i in lab:
    if i not in seen: print('unreachable',lab[i])
ext=inner.exterior
for i,l in lab.items():
    f=faces[i]; fl=f.exterior.intersection(ext.buffer(0.02)).length
    mrr=f.minimum_rotated_rectangle; 
    import shapely
    w=2*shapely.maximum_inscribed_circle(f).length if hasattr(shapely,'maximum_inscribed_circle') else 0
    if l['type'] in ('living','bedroom','kitchen'):
        print(l.get('unit'),l['type'],round(f.area,1),'facade',round(fl,2),'inscribed d',round(w,2))
