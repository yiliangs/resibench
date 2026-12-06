import json
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize
d=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
o=json.load(open('layout.json'))
P=Polygon(d['outline']); F=o['facade']
inner=P.buffer(-F,join_style=2)
cores=[Polygon(c['polygon']) for c in d['cores']]
bands=[LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2) for w in o['walls'] if w['thickness']>0]
lines=[LineString(w['path']) for w in o['walls'] if w['thickness']==0]
free=inner.difference(unary_union(bands+cores))
# split by zero lines
import shapely
parts=[free]
for ln in lines:
    np=[]
    for g in parts:
        r=shapely.ops.split(g,ln) if g.intersects(ln) else [g]
        np+= list(r.geoms) if hasattr(r,'geoms') else list(r)
    parts=[]
    for g in np:
        parts+= list(g.geoms) if hasattr(g,'geoms') else [g]
faces=[]
for g in parts: faces+= list(g.geoms) if hasattr(g,'geoms') else [g]
used=set(); tot={}
for l in o['labels']:
    pt=Point(l['at']); hit=[i for i,f in enumerate(faces) if f.contains(pt)]
    if not hit: print('LABEL MISS',l); continue
    i=hit[0]; used.add(i); a=faces[i].area
    print(f"{str(l.get('unit')):5}{l['type']:10}{a:7.2f}")
    if l['type']!='balcony': tot[l.get('unit')]=tot.get(l.get('unit'),0)+a
print(tot)
for i,f in enumerate(faces):
    if i not in used and f.area>0.05: print('unused',round(f.area,2),[round(c,2) for c in f.representative_point().coords[0]])
for c in cores:
    for b in bands:
        if b.intersection(c).area>0.001: print('core overlap',b.intersection(c).area)
for dr in o['doors']:
    pt=Point(dr['at'])
    if not any(b.buffer(0.01).contains(pt) for b in bands): print('door not in wall',dr)
import sys
from geo import toL
for l in o['labels']:
    if l['type']=='corridor' and 'unit' not in l:
        f=[f for f in faces if f.contains(Point(l['at']))][0]
        print([toL(p) for p in f.exterior.coords])
import math
lab={}
for l in o['labels']:
    for i,f in enumerate(faces):
        if f.contains(Point(l['at'])): lab[i]=f"{l.get('unit')}:{l['type']}"
for dr in o['doors']:
    x,y=dr['at']
    for w in o['walls']:
        ls=LineString(w['path'])
        if ls.distance(Point(x,y))<0.02 and w['thickness']>0:
            break
    # find segment direction
    p=w['path']; best=None
    for a,b in zip(p,p[1:]):
        s=LineString([a,b]).distance(Point(x,y))
        if best is None or s<best[0]: best=(s,a,b)
    _,a,b=best; dx,dy=b[0]-a[0],b[1]-a[1]; n=math.hypot(dx,dy); dx/=n; dy/=n
    off=w['thickness']/2+0.05; side=[]
    for sg in (1,-1):
      res=[]
      for t in (-dr['width']/2+0.02,0,dr['width']/2-0.02):
        q=Point(x+dx*t-dy*off*sg,y+dy*t+dx*off*sg)
        h=[lab.get(i,'?%d'%i) for i,f in enumerate(faces) if f.contains(q)]
        res.append(h[0] if h else 'WALL/none')
      side.append(res)
    print(dr['kind'],side)
