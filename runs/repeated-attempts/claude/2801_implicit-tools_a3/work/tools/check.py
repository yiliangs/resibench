import json, math, sys
from shapely.geometry import Polygon, LineString, Point, MultiLineString
from shapely.ops import unary_union, polygonize, split
d=json.load(open('/home/agent/work/input.json'))
o=json.load(open(sys.argv[1] if len(sys.argv)>1 else '/home/agent/work/layout.json'))
th=math.atan2(-2.08,12.96); c,s=math.cos(th),math.sin(th)
def L(p): x,y=p; return (round(x*c+y*s,2), round(-x*s+y*c,2))
out=Polygon(d['outline'])
inner=out.buffer(-o['facade'],join_style=2)
cores=[]
for co in d['cores']:
    pg=co['polygon']; cores.append(Polygon(pg['exterior'],pg.get('holes',[])) if isinstance(pg,dict) else Polygon(pg))
solid=[]; zero=[]
for w in o['walls']:
    ls=LineString(w['path'])
    if w['thickness']>0: solid.append(ls.buffer(w['thickness']/2,cap_style=2,join_style=2))
    else: zero.append(ls)
free=inner.difference(unary_union(solid+cores))
# split by zero lines
bnd=unary_union([free.boundary]+zero)
polys=[p for p in polygonize(bnd) if free.contains(p.representative_point())]
print('spaces',len(polys))
lab={}
used=set()
for l in o['labels']:
    pt=Point(l['at']); hit=[i for i,p in enumerate(polys) if p.contains(pt)]
    if not hit: print('LABEL MISS',l, L(l['at'])); continue
    i=hit[0]
    if i in used: print('DOUBLE LABEL',l)
    used.add(i); lab[i]=l
tot={}
for i,l in lab.items():
    a=polys[i].area; u=l.get('unit')
    tot[u]=tot.get(u,0)+(a if l['type']!='balcony' else 0)
    p=polys[i]
    touch_fac = p.buffer(0.05).intersects(out.exterior.buffer(o['facade']+0.02)) 
    mrr=p.minimum_rotated_rectangle; 
    ed=[LineString([mrr.exterior.coords[k],mrr.exterior.coords[k+1]]).length for k in range(2)]
    print(f"{str(u):5} {l['type']:10} {a:6.2f}  minw {min(ed):.2f} fac={touch_fac} at {L(l['at'])}")
for i,p in enumerate(polys):
    if i not in used and p.area>0.05: print('UNLABELED',round(p.area,2),L(p.representative_point().coords[0]))
print({k:round(v,1) for k,v in tot.items()})
# doors
for dr in o['doors']:
    pt=Point(dr['at'])
    # find wall
    best=None
    for w in o['walls']:
        ls=LineString(w['path'])
        if ls.distance(pt)<max(w['thickness']/2,0.02)+1e-6:
            best=w;break
    if best is None: print('DOOR NOT IN WALL',dr,L(dr['at']));continue
    ls=LineString(best['path']); pr=ls.project(pt)
    a=ls.interpolate(max(pr-0.01,0)); b=ls.interpolate(min(pr+0.01,ls.length))
    dx,dy=b.x-a.x,b.y-a.y; n=math.hypot(dx,dy); nx,ny=-dy/n,dx/n
    off=best['thickness']/2+0.08
    sides=[]
    for sg in (1,-1):
        q=Point(pt.x+sg*nx*off,pt.y+sg*ny*off)
        h=[i for i,p in enumerate(polys) if p.contains(q)]
        sides.append((lab[h[0]]['type'],lab[h[0]].get('unit')) if h and h[0] in lab else ('?' if not h else 'unl'))
    # check door width fits: both ends along wall within those spaces
    print('door',dr['kind'],dr['width'],L(dr['at']),sides)
print('--- door width check')
for dr in o['doors']:
    pt=Point(dr['at'])
    w=[w for w in o['walls'] if LineString(w['path']).distance(pt)<max(w['thickness']/2,0.02)+1e-6][0]
    ls=LineString(w['path']); pr=ls.project(pt)
    a=ls.interpolate(pr-0.01); b=ls.interpolate(pr+0.01)
    dx,dy=b.x-a.x,b.y-a.y; n=math.hypot(dx,dy); ux,uy=dx/n,dy/n; nx,ny=-uy,ux
    off=w['thickness']/2+0.05
    for sg in (1,-1):
        ids=set()
        for t in (-dr['width']/2,0,dr['width']/2):
            q=Point(pt.x+ux*t+sg*nx*off,pt.y+uy*t+sg*ny*off)
            h=[i for i,p in enumerate(polys) if p.contains(q)]
            ids.add(h[0] if h else None)
        if len(ids)!=1 or None in ids: print('BAD',dr,L(dr['at']),sg,ids)
print('ok')
