import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
D=json.load(open('/home/agent/work/input.json'))
L=json.load(open('/home/agent/work/layout.json'))
outline=Polygon(D['outline']); cores=[Polygon(c['polygon']) for c in D['cores']]
F=L['facade']
fb=outline.difference(outline.buffer(-F,join_style=2))
def band(w):
    pts=w['path']; th=w['thickness']
    ls=LineString(pts)
    return ls.buffer(max(th,0.002)/2,cap_style=2,join_style=2)
wb=unary_union([band(w) for w in L['walls']])
cu=unary_union(cores)
free=outline.buffer(-F,join_style=2).difference(wb).difference(cu)
polys=[g for g in (free.geoms if isinstance(free,MultiPolygon) else [free]) if g.area>1e-6]
def comp(p):
    for i,g in enumerate(polys):
        if g.contains(Point(p)): return i
    return None
lab={}
for lb in L['labels']:
    lab[comp(lb['at'])]=(lb['type'],lb.get('unit'))
print('components',len(polys),'labels',len(L['labels']))
# door side check
print('--- doors ---')
for d in L['doors']:
    p=Point(d['at'])
    # find wall
    best=None;bd=1e9
    for w in L['walls']:
        if w['thickness']<=0: continue
        ls=LineString(w['path']); dd=ls.distance(p)
        if dd<bd: bd=dd;best=w
    ls=LineString(best['path']); frac=ls.project(p)
    # tangent
    a=ls.interpolate(max(0,frac-0.05)); b=ls.interpolate(min(ls.length,frac+0.05))
    tx,ty=b.x-a.x,b.y-a.y; n=math.hypot(tx,ty); nx,ny=-ty/n,tx/n
    off=best['thickness']/2+0.06
    c1=comp((p.x+nx*off,p.y+ny*off)); c2=comp((p.x-nx*off,p.y-ny*off))
    l1=lab.get(c1); l2=lab.get(c2)
    flag='' if (l1 and l2 and c1!=c2) else '  <-- CHECK'
    print('%-9s w%.2f %s | %s%s'%(d['kind'],d['width'],l1,l2,flag))
# unit program
print('--- program ---')
from collections import defaultdict
cnt=defaultdict(lambda: defaultdict(int)); area=defaultdict(float)
for i,g in enumerate(polys):
    ty,u=lab[i]
    if u is not None:
        cnt[u][ty]+=1; area[u]+=g.area
for u in range(4):
    r=cnt[u]['living']+cnt[u]['bedroom']+0.5*cnt[u]['kitchen']
    print('unit',u,'rooms=%.1f'%r,'net=%.2f'%area[u],dict(cnt[u]))
# core overlap with rooms
for i,c in enumerate(cores):
    ov=c.intersection(free).area
    if ov>1e-6: print('CORE OVERLAP ROOM',i,ov)
# coordinate decimals
bad=[c for w in L['walls'] for pt in w['path'] for c in pt if round(c,2)!=c]
print('non-2dp coords:',len(bad))
print('facade',F,'walls',len(L['walls']),'doors',len(L['doors']))
