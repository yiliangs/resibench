import json
import numpy as np
from shapely.geometry import Polygon,LineString,Point,MultiPolygon
from shapely.ops import unary_union,split as shsplit
data=json.load(open('/home/agent/work/input.json'))
lay=json.load(open('/home/agent/work/layout.json'))
outline=Polygon(data['outline']);FAC=lay['facade']
core=Polygon(data['cores'][0]['polygon'])
inner=outline.buffer(-FAC,join_style=2);fb=outline.difference(inner)
def wpoly(w):
    if w['thickness']<=0:return None
    return LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2)
wu=unary_union([p for p in (wpoly(w) for w in lay['walls']) if p])
zero=[LineString(w['path']) for w in lay['walls'] if w['thickness']<=0]

def spaces(obst):
    sp=outline.difference(obst)
    ps=list(sp.geoms) if isinstance(sp,MultiPolygon) else [sp]
    for zl in zero:
        nw=[]
        for p in ps:
            nw.extend(list(shsplit(p,zl).geoms) if p.intersects(zl) else [p])
        ps=nw
    return [p for p in ps if p.area>1e-4]

base=spaces(unary_union([fb,wu,core]))
def idx(pt):
    for i,p in enumerate(base):
        if p.contains(pt):return i
    return None
# door rects
rects=[]
for d in lay['doors']:
    pt=Point(d['at']);best=None;bd=1e9
    for w in lay['walls']:
        if w['thickness']<=0:continue
        ls=LineString(w['path']);dist=ls.distance(pt)
        if dist<bd:bd=dist;best=w
    assert bd<0.2, ('door off wall',d,bd)
    coords=list(LineString(best['path']).coords);seg=None
    for a,b in zip(coords[:-1],coords[1:]):
        if LineString([a,b]).distance(pt)<0.25:
            seg=np.array(b)-np.array(a);break
    if seg is None:seg=np.array(coords[1])-np.array(coords[0])
    seg=seg/np.linalg.norm(seg);perp=np.array([-seg[1],seg[0]])
    c=np.array(d['at']);hw=d['width']/2;ht=best['thickness']/2+0.03
    rects.append(Polygon([c+seg*hw+perp*ht,c+seg*hw-perp*ht,c-seg*hw-perp*ht,c-seg*hw+perp*ht]))
opened=spaces(unary_union([fb,wu.difference(unary_union(rects)),core]))
def oidx(pt):
    for i,p in enumerate(opened):
        if p.contains(pt):return i
    return None
# components via adjacency of opened spaces
n=len(opened);parent=list(range(n))
def find(x):
    while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
    return x
def union(a,b):
    ra,rb=find(a),find(b)
    if ra!=rb:parent[ra]=rb
for i in range(n):
    for j in range(i+1,n):
        if opened[i].touches(opened[j]) or opened[i].distance(opened[j])<1e-6:
            union(i,j)
# map labels
lab_comp={}
for l in lay['labels']:
    lab_comp[(l['type'],l.get('unit'),tuple(l['at']))]=find(oidx(Point(l['at'])))
comps={}
for k,c in lab_comp.items():comps.setdefault(c,[]).append(k)
print('opened components with labels:')
for c,ks in comps.items():
    print(' comp',c,[(k[0],k[1]) for k in ks])
# corridor comp
corr=[c for k,c in lab_comp.items() if k[0]=='corridor' and k[1] is None][0]
ok=all(c==corr for k,c in lab_comp.items())
print('ALL labeled spaces connected to public corridor:',ok)
# core adjacency to corridor
corrpoly=opened[oidx(Point([l['at'] for l in lay['labels'] if l['type']=='corridor' and l.get('unit') is None][0]))]
print('corridor touches core:',corrpoly.distance(core)<0.35)
print('max wall th',max(w['thickness'] for w in lay['walls']),'facade',FAC)
