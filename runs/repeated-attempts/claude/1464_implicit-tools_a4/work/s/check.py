import json
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize
inp=json.load(open('inp.json')); o=json.load(open('/home/agent/work/layout.json'))
prog={0:71,1:82,2:82,3:83,4:73,5:82}
plate=Polygon(inp['outline'])
inner=plate.buffer(-o['facade'],join_style=2)
cores=[Polygon(c['polygon']) for c in inp['cores']]
wl=[]; lines=[]
for w in o['walls']:
    ls=LineString(w['path'])
    lines.append(ls)
    if w['thickness']>0: wl.append(ls.buffer(w['thickness']/2,cap_style=2,join_style=2))
solid=unary_union(wl+cores)
free=inner.difference(solid)
# split by zero-thickness lines
zl=[LineString(w['path']) for w in o['walls'] if w['thickness']==0]
from shapely.ops import split
polys=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
for z in zl:
    np_=[]
    for p in polys:
        if p.intersects(z):
            np_+= list(split(p,z.buffer(0.0).boundary if False else z).geoms)
        else: np_.append(p)
    polys=np_
lab={}
for i,l in enumerate(o['labels']):
    pt=Point(l['at']); hit=[j for j,p in enumerate(polys) if p.contains(pt)]
    if len(hit)!=1: print('LABEL problem',l,hit)
    else:
        if hit[0] in lab: print('DOUBLE label',l,o['labels'][lab[hit[0]]])
        lab[hit[0]]=i
for j,p in enumerate(polys):
    if j not in lab and p.area>0.05: print('unlabelled space area %.2f at'%p.area, p.representative_point())
ua={}
for j,i in lab.items():
    l=o['labels'][i]; a=polys[j].area
    u=l.get('unit')
    print(u,l['type'],round(a,2), 'touchFacade' if polys[j].buffer(0.05).intersects(plate.exterior.buffer(o['facade']+0.01)) else '')
    if u is not None and l['type']!='balcony': ua[u]=ua.get(u,0)+a
for u in sorted(ua): print('unit',u,round(ua[u],1),'target',prog[u], '%+.1f%%'%(100*(ua[u]-prog[u])/prog[u]))
# doors
def lab_at(pt):
    for j,p in enumerate(polys):
        if p.contains(pt): return o['labels'][lab[j]] if j in lab else 'UNL'
    for k,c in enumerate(cores):
        if c.buffer(0.02).contains(pt): return 'core-'+inp['cores'][k]['type']
    return None
import math
for dr in o['doors']:
    pt=Point(dr['at'])
    best=None
    for w,ls in zip(o['walls'],lines):
        dd=ls.distance(pt)
        if dd<0.03 and (best is None or dd<best[0]): best=(dd,w,ls)
    if not best: print('door not on wall',dr); continue
    _,w,ls=best
    # direction of segment near point
    pr=ls.project(pt); a=ls.interpolate(max(pr-0.05,0)); b=ls.interpolate(min(pr+0.05,ls.length))
    dx,dy=b.x-a.x,b.y-a.y; L=math.hypot(dx,dy); nx,ny=-dy/L,dx/L
    off=w['thickness']/2+0.08
    s1=lab_at(Point(pt.x+nx*off,pt.y+ny*off)); s2=lab_at(Point(pt.x-nx*off,pt.y-ny*off))
    f=lambda s: s if isinstance(s,str) or s is None else '%s/%s'%(s['type'],s.get('unit'))
    print('door',dr['kind'],f(s1),'<->',f(s2))
