import json, sys
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
exec(open('rot.py').read().split('for i in')[0])
d=json.load(open('layout.json'))
out=Polygon(O); core=Polygon(C)
inner=out.buffer(-d['facade'],join_style=2)
solids=[out.difference(inner), core]
zero=[]
for w in d['walls']:
    ls=LineString(w['path'])
    if w['thickness']>0: solids.append(ls.buffer(w['thickness']/2,cap_style=2,join_style=2))
    else: zero.append(ls)
S=unary_union(solids)
free=out.difference(S)
# split by zero lines
from shapely.ops import split
geoms=list(getattr(free,'geoms',[free]))
for z in zero:
    ng=[]
    for g in geoms:
        r=split(g,z); ng+=list(r.geoms)
    geoms=ng
spaces=[]
for g in geoms:
    labs=[l for l in d['labels'] if g.buffer(1e-6).contains(Point(l['at']))]
    spaces.append((g,labs))
units={}
for g,labs in spaces:
    if len(labs)!=1: print('SPACE area %.2f labels %d'%(g.area,len(labs)), [l['type'] for l in labs], g.representative_point())
    for l in labs:
        print('%-10s u=%s %.2f'%(l['type'],l.get('unit'),g.area))
        units[l.get('unit')]=units.get(l.get('unit'),0)+g.area
print(units)
for l in d['labels']:
    if S.contains(Point(l['at'])): print('label in wall',l)
# doors: check which spaces on both sides
for dr in d['doors']:
    p=Point(dr['at'])
    near=[ (i,[l['type']+str(l.get('unit')) for l in labs]) for i,(g,labs) in enumerate(spaces) if g.distance(p)<0.2]
    print(dr['kind'],dr['width'],[n[1] for n in near])
print('--- door width fit')
import math
for dr in d['doors']:
    p=Point(dr['at'])
    # find wall containing door
    best=None
    for w in d['walls']:
        ls=LineString(w['path'])
        if ls.distance(p)<0.02: best=w;break
    pts=best['path']
    for a,b in zip(pts,pts[1:]):
        if LineString([a,b]).distance(p)<0.02: break
    dx,dy=b[0]-a[0],b[1]-a[1]; n=math.hypot(dx,dy); dx/=n; dy/=n
    h=dr['width']/2; t=best['thickness']/2+0.03
    ok=True
    for sgn in (-1,1):
        q=(p.x+sgn*h*dx,p.y+sgn*h*dy)
        for side in (-1,1):
            r=Point(q[0]-side*dy*t,q[1]+side*dx*t)
            if not free.contains(r): ok=False
    print(dr['kind'],dr['at'],'OK' if ok else 'BAD')
