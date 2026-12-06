import json, zlib, struct
import numpy as np, shapely
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize
from data import D
L=json.load(open('layout.json'))
ol=Polygon(D['outline']); f=L['facade']
cores=[Polygon(k['polygon']) for k in D['cores']]
segs=[];gs=[]
for w in L['walls']:
    if w['thickness']>0: gs.append(LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2))
band=ol.difference(ol.buffer(-f,join_style=2))
solid=unary_union(gs+[band])
free=ol.difference(solid).difference(unary_union(cores))
lines=[LineString(w['path']) for w in L['walls'] if w['thickness']==0]
faces=[g for g in polygonize(unary_union([free.boundary]+lines)) if free.contains(g.representative_point())]
lab={}
for i,l in enumerate(L['labels']):
    h=[j for j,g in enumerate(faces) if g.contains(Point(l['at']))]
    assert len(h)==1,(l,h); lab[h[0]]=l
tot={}
for j,l in lab.items():
    if 'unit' in l and l['type']!='balcony': tot[l['unit']]=tot.get(l['unit'],0)+faces[j].area
print({k:round(v,2) for k,v in sorted(tot.items())})
print('unlabelled',[round(g.area,2) for j,g in enumerate(faces) if j not in lab and g.area>0.01])
# wall overlap with cores
for w in L['walls']:
    if w['thickness']>0:
        g=LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2)
        for c in cores:
            a=g.intersection(c).area
            if a>1e-4: print('wall-core overlap',round(a,4),w['path'])
    for p in w['path']:
        if not ol.buffer(1e-6).contains(Point(p)): print('wall pt outside',p)
# doors: find wall it's in, probe both sides
class _G:
    def __init__(s): s.adj={}
    def add_node(s,a): s.adj.setdefault(a,set())
    def add_edge(s,a,b): s.add_node(a); s.add_node(b); s.adj[a].add(b); s.adj[b].add(a)
G=_G()
def comps(G):
    seen=set()
    for n in G.adj:
        if n in seen: continue
        st=[n]; c=set()
        while st:
            x=st.pop()
            if x in c: continue
            c.add(x); st.extend(G.adj[x])
        seen|=c; yield c
def name(j):
    l=lab.get(j); return None if l is None else (l.get('unit'),l['type'],j)
for d in L['doors']:
    p=Point(d['at'])
    best=None
    for w in L['walls']:
        ls=LineString(w['path'])
        if ls.distance(p)<0.02: best=w;break
    assert best, d
    ls=LineString(best['path']); s=ls.project(p)
    a=ls.interpolate(max(s-0.01,0)); b=ls.interpolate(min(s+0.01,ls.length))
    dx,dy=b.x-a.x,b.y-a.y; n=(dx*dx+dy*dy)**.5; nx_,ny=-dy/n,dx/n
    off=best['thickness']/2+0.1
    sides=[]
    for sg in (1,-1):
        q=Point(d['at'][0]+sg*nx_*off,d['at'][1]+sg*ny*off)
        h=[j for j,g in enumerate(faces) if g.contains(q)]
        sides.append(name(h[0]) if h else None)
    # check door span fits in faces
    print(d['kind'],d['width'],sides[0][:2] if sides[0] else None,'<->',sides[1][:2] if sides[1] else None)
    if sides[0] and sides[1]: G.add_edge(sides[0],sides[1])
for j,l in lab.items():
    G.add_node(name(j))
# zero-wall adjacency
for j in lab:
    for k in lab:
        if j<k and faces[j].distance(faces[k])<1e-6 and faces[j].intersection(faces[k]).length>0.5 and lab[j].get('unit')==lab[k].get('unit'):
            G.add_edge(name(j),name(k))
for comp in comps(G):
    print(sorted(set(str(x[0]) for x in comp)), len(comp), any(x[0] is None for x in comp))
for j,l in lab.items():
    for c in cores:
        if 'unit' in l and faces[j].distance(c)<0.003: print('UNIT TOUCHES CORE',l, faces[j].intersection(c.buffer(0.003)).area)
# render
W_,H_=1300,560; sc=21
img=np.full((H_,W_,3),255,np.uint8)
xs,ys=np.meshgrid(np.arange(W_),np.arange(H_)); X=xs/sc-0.5; Y=(H_-ys)/sc-0.5
cols={'living':(250,200,120),'kitchen':(240,150,150),'bedroom':(150,200,250),'bathroom':(120,230,230),'corridor':(220,220,160),'storeroom':(190,170,220),'balcony':(170,230,150)}
for j,l in lab.items():
    m=shapely.contains_xy(faces[j],X,Y); c=cols[l['type']]
    if 'unit' not in l: c=(255,255,0)
    img[m]=c
img[shapely.contains_xy(solid,X,Y)]=(40,40,40)
img[shapely.contains_xy(unary_union(cores),X,Y)]=(255,0,0)
for d in L['doors']:
    m=(X-d['at'][0])**2+(Y-d['at'][1])**2<(d['width']/2)**2
    img[m&shapely.contains_xy(solid,X,Y)]=(0,160,0)
raw=b''.join(b'\x00'+img[r].tobytes() for r in range(H_))
def ch(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
open('plan.png','wb').write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',W_,H_,8,2,0,0,0))+ch(b'IDAT',zlib.compress(raw))+ch(b'IEND',b''))
