import json, sys
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from data import D
L=json.load(open(sys.argv[1] if len(sys.argv)>1 else 'layout.json'))
O=Polygon(D['outline'])
F=L['facade']
inner=O.buffer(-F,join_style=2)
cores=[]
for c in D['cores']:
    p=c['polygon']
    cores.append(Polygon(p) if isinstance(p,list) else Polygon(p['exterior'],p.get('holes',[])))
wg=[]
for w in L['walls']:
    ls=LineString(w['path'])
    wg.append((ls, ls.buffer(w['thickness']/2,cap_style=2,join_style=2) if w['thickness']>0 else ls.buffer(0.001,cap_style=2)))
W=unary_union([g for _,g in wg])
space=inner.difference(W).difference(unary_union(cores))
comps=list(space.geoms) if space.geom_type=='MultiPolygon' else [space]
lab={}
for i,l in enumerate(L['labels']):
    pt=Point(l['at'])
    hit=[j for j,c in enumerate(comps) if c.contains(pt)]
    if not hit: print('LABEL MISS',l); continue
    j=hit[0]
    if j in lab: print('DUP LABEL',l,L['labels'][lab[j]])
    lab[j]=i
units={}
for j,c in enumerate(comps):
    if j not in lab:
        if c.area>0.05: print('UNLABELED comp area %.2f at'%c.area, c.representative_point())
        continue
    l=L['labels'][lab[j]]
    u=l.get('unit','pub')
    units.setdefault(u,[]).append((l['type'],round(c.area,2)))
    # core touch check
    if 'unit' in l:
        for k,co in enumerate(cores):
            if c.distance(co)<0.02: print('ROOM TOUCHES CORE',l, D['cores'][k]['type'])
for u,rs in sorted(units.items(),key=lambda x:str(x[0])):
    tgt = D['programme'][u]['net_area'] if u!='pub' else 0
    print(u, 'total %.1f target %s'%(sum(a for _,a in rs),tgt), rs)
# doors
def compof(pt):
    for j,c in enumerate(comps):
        if c.distance(pt)<1e-6 and c.contains(pt): return j
    return None
for d in L['doors']:
    pt=Point(d['at'])
    # find wall containing
    best=min(range(len(wg)),key=lambda k: wg[k][0].distance(pt))
    ls=wg[best][0]; t=L['walls'][best]['thickness']
    if ls.distance(pt)>0.03: print('DOOR OFF WALL',d)
    s=ls.project(pt)
    a=ls.interpolate(max(0,s-d['width']/2)); b=ls.interpolate(min(ls.length,s+d['width']/2))
    import math
    dx,dy=b.x-a.x,b.y-a.y; n=math.hypot(dx,dy); nx,ny=-dy/n,dx/n
    off=t/2+0.05
    sides=[]
    for sg in (1,-1):
        pa=Point(a.x+sg*nx*off,a.y+sg*ny*off); pb=Point(b.x+sg*nx*off,b.y+sg*ny*off)
        ja,jb=compof(pa),compof(pb)
        sides.append((ja,jb))
    def nm(j):
        if j is None: return None
        l=L['labels'][lab[j]] if j in lab else None
        return (l['type'],l.get('unit')) if l else 'unl'
    ok=all(s[0]==s[1] and s[0] is not None for s in sides)
    print('DOOR',d['kind'],d['width'],'OK' if ok else 'BAD', [ (nm(s[0]),nm(s[1])) for s in sides])
