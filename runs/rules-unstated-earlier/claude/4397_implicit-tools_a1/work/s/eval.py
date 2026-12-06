import sys,json; sys.path.insert(0,'/home/agent/work/s')
from geo import *
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
L=json.load(open('/home/agent/work/layout.json'))
out=Polygon(d['outline']); F=L['facade']
inner=out.buffer(-F,join_style=2)
cores=[]
for co in d['cores']:
    e,h=cpoly(co['polygon']); cores.append((co['type'],Polygon(e,h)))
coreU=unary_union([Polygon(c.exterior) for _,c in cores])
wb=[]; zl=[]
for wl in L['walls']:
    ls=LineString(wl['path'])
    if wl['thickness']==0: zl.append(ls.buffer(0.003,cap_style=2))
    else: wb.append(ls.buffer(wl['thickness']/2,cap_style=3,join_style=2))
WU=unary_union(wb)
free=inner.difference(WU).difference(coreU).difference(unary_union(zl))
polys=[g for g in getattr(free,'geoms',[free]) if g.area>0.05]
lab={}
for i,l in enumerate(L['labels']):
    pt=Point(l['at']); hit=[k for k,g in enumerate(polys) if g.contains(pt)]
    if len(hit)!=1: print('LABEL problem',l,hit); continue
    if hit[0] in lab: print('DOUBLE label',l,lab[hit[0]])
    lab[hit[0]]=l
for k,g in enumerate(polys):
    if k not in lab: print('UNLABELLED region area %.2f at'%g.area, [round(v,2) for v in toL(g.representative_point().coords[0])])
units={}
for k,l in lab.items():
    g=polys[k]; u=l.get('unit','pub')
    units.setdefault(u,[]).append((l['type'],round(g.area,2),k))
    # core touching
    for ty,c in cores:
        if g.distance(c)<0.01 and not (u=='pub'):
            print('ROOM touches core',u,l['type'],ty)
tgt={p['unit_index']:p['net_area'] for p in d['programme']}
for u in sorted(units,key=str):
    s=sum(a for _,a,_ in units[u])
    print(u, round(s,1), tgt.get(u), [(t,a) for t,a,_ in units[u]])
# doors
def regat(p):
    for k,g in enumerate(polys):
        if g.distance(Point(p))<1e-6 or g.contains(Point(p)): return k
for dr in L['doors']:
    p=Point(dr['at'])
    # find wall containing
    best=None
    for wl in L['walls']:
        ls=LineString(wl['path'])
        if ls.distance(p)<0.02 and wl['thickness']>0: best=wl;break
    if not best: print('door not in wall',dr); continue
    ls=LineString(best['path'])
    # direction at that point
    s=ls.project(p); a=ls.interpolate(max(0,s-0.01)); b=ls.interpolate(min(ls.length,s+0.01))
    dx,dy=b.x-a.x,b.y-a.y; n=math.hypot(dx,dy); dx/=n; dy/=n
    off=best['thickness']/2+0.05
    sides=[]
    for sg in (1,-1):
        ks=set()
        for f in (-0.5,0,0.5):
            q=(p.x+dx*f*dr['width']+sg*(-dy)*off, p.y+dy*f*dr['width']+sg*dx*off)
            k=None
            for kk,g in enumerate(polys):
                if g.contains(Point(q)): k=kk
            ks.add(k)
        sides.append(ks)
    names=[[ (lab[k]['type'],lab[k].get('unit')) if k in lab else k for k in s] for s in sides]
    ok=all(len(s)==1 and None not in s for s in sides)
    print('door',dr['kind'],[round(v,2) for v in toL(dr['at'])],names, '' if ok else '<<<< CHECK')
print('--- facade contact (m) for habitable rooms')
ib=inner.exterior
for k,l in lab.items():
    if l['type'] in ('living','bedroom','kitchen'):
        g=polys[k]
        c=g.exterior.intersection(ib.buffer(0.02)).length
        print(l.get('unit'),l['type'],round(polys[k].area,1),'facade',round(c,2), 'minw', round(2*g.area/g.length,2))
