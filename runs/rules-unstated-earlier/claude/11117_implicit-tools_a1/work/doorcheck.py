import json,numpy as np
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union,polygonize
d=json.load(open('in.json'));L=json.load(open('layout.json'))
OUT=Polygon(d['outline']);inner=OUT.buffer(-L['facade'],join_style=2)
cores=unary_union([Polygon(c['polygon']) for c in d['cores']])
wp=[];zl=[]
for w in L['walls']:
    ls=LineString(w['path'])
    (wp if w['thickness']>0 else zl).append(ls.buffer(w['thickness']/2,cap_style=2,join_style=2) if w['thickness']>0 else ls)
free=inner.difference(unary_union(wp)).difference(cores)
faces=[f for f in polygonize(unary_union([free.boundary]+zl)) if free.contains(f.representative_point())]
lab=L['labels']
def fl(f):
    for i,l in enumerate(lab):
        if f.contains(Point(l['at'])): return i
fid=[fl(f) for f in faces]
def where(p):
    for f,i in zip(faces,fid):
        if f.buffer(1e-6).contains(Point(p)): return i
    return 'core' if cores.buffer(0.01).contains(Point(p)) else None
import collections
G=collections.defaultdict(set)
for k,dr in enumerate(L['doors']):
    p=np.array(dr['at'])
    # find wall
    best=None
    for w in L['walls']:
        ls=LineString(w['path'])
        if ls.distance(Point(p))<0.03 and w['thickness']>0: best=w;break
    if best is None: print('door not on wall',k,dr);continue
    ls=LineString(best['path']); s=ls.project(Point(p)); a=np.array(ls.interpolate(s-0.01).coords[0]); b=np.array(ls.interpolate(s+0.01).coords[0])
    t=(b-a)/np.linalg.norm(b-a); n=np.array([-t[1],t[0]]); h=best['thickness']/2+0.05
    sides=[]
    for sg in (1,-1):
        ids=set(where(p+sg*n*h+e*t*dr['width']/2) for e in (-1,0,1))
        sides.append(ids)
    ok=all(len(x)==1 for x in sides)
    A=list(sides[0])[0];B=list(sides[1])[0]
    nm=lambda i: (lab[i]['type'],lab[i].get('unit')) if isinstance(i,int) else i
    print(k,dr['kind'],nm(A),nm(B),'' if ok else 'BAD '+str([[nm(i) for i in x] for x in sides]))
    if ok and isinstance(A,int) and isinstance(B,int): G[A].add(B);G[B].add(A)
# open adjacency via zero walls
for z in zl:
    m=z.interpolate(0.5,normalized=True); n_=None
    c=[i for f,i in zip(faces,fid) if f.distance(m)<1e-6]
    if len(c)==2: G[c[0]].add(c[1]);G[c[1]].add(c[0])
# reach from public corridors
pub=[i for i,l in enumerate(lab) if 'unit' not in l]
seen=set(pub);st=list(pub)
while st:
    x=st.pop()
    for y in G[x]:
        if y not in seen: seen.add(y);st.append(y)
print('unreached',[ (lab[i]['type'],lab[i].get('unit')) for i in range(len(lab)) if i not in seen])
