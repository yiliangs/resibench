import json, math, sys
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, polygonize
d=json.load(open('inp.json')); o=json.load(open(sys.argv[1] if len(sys.argv)>1 else 'layout.json'))
outl=Polygon(d['outline']); F=o['facade']
inner=outl.buffer(-F,join_style=2)
cores=[]
for c in d['cores']:
    p=c['polygon']; cores.append(Polygon(p['exterior'],p.get('holes',[])) if isinstance(p,dict) else Polygon(p))
wb=[]; zl=[]
for w in o['walls']:
    ls=LineString(w['path'])
    if w['thickness']>0: wb.append(ls.buffer(w['thickness']/2,cap_style=2,join_style=2))
    else: zl.append(ls)
walls=unary_union(wb)
space=inner.difference(walls).difference(unary_union(cores))
# split by zero lines
geoms=list(space.geoms) if hasattr(space,'geoms') else [space]
lines=unary_union([g.boundary for g in geoms]+zl)
polys=[p for p in polygonize(lines) if space.contains(p.representative_point()) and p.area>1e-4]
print('n polys',len(polys))
lab_of={}
tot={}
for i,l in enumerate(o['labels']):
    pt=Point(l['at']); hit=[j for j,p in enumerate(polys) if p.contains(pt)]
    if len(hit)!=1: print('LABEL PROBLEM',i,l,hit); continue
    j=hit[0]
    if j in lab_of: print('DUP label in poly',l,o['labels'][lab_of[j]])
    lab_of[j]=i
for j,i in sorted(lab_of.items(), key=lambda x:(str(o['labels'][x[1]].get('unit')),x[1])):
    l=o['labels'][i]; a=polys[j].area
    tot[l.get('unit')]=tot.get(l.get('unit'),0)+a
    touch=[k for k,c in enumerate(cores) if polys[j].distance(c)<0.02]
    print(l.get('unit'),l['type'],round(a,2),'TOUCHCORE' if touch else '', touch)
for j,p in enumerate(polys):
    if j not in lab_of and p.area>0.3: print('unlabelled',round(p.area,2),p.representative_point())
print({k:round(v,1) for k,v in tot.items()})
for pr in d['programme']: print(pr['unit_index'],pr['net_area'],round(tot.get(pr['unit_index'],0),1))
# doors
def poly_at(pt):
    for j,p in enumerate(polys):
        if p.distance(pt)<0.005 and p.contains(pt): return j
    return None
for dr in o['doors']:
    pt=Point(dr['at'])
    # find wall containing
    best=None
    for w in o['walls']:
        if w['thickness']==0: continue
        ls=LineString(w['path'])
        if ls.distance(pt)<w['thickness']/2:
            best=w;break
    if not best: print('DOOR not in wall',dr);continue
    ls=LineString(best['path']); dpos=ls.project(pt)
    a=ls.interpolate(max(dpos-0.01,0)); b=ls.interpolate(min(dpos+0.01,ls.length))
    dx,dy=b.x-a.x,b.y-a.y; n=math.hypot(dx,dy); nx,ny=-dy/n,dx/n
    t=best['thickness']/2+0.05
    sides=[]
    for sg in (1,-1):
        q=Point(pt.x+sg*nx*t,pt.y+sg*ny*t); j=poly_at(q)
        sides.append(o['labels'][lab_of[j]].get('unit','P')+0 if False else ((o['labels'][lab_of[j]].get('unit','PUB'),o['labels'][lab_of[j]]['type']) if j in lab_of else None))
    # check door width fits: ends
    ok=True
    for sg in (-1,1):
        e=ls.interpolate(dpos+sg*dr['width']/2)
        for s2 in (1,-1):
            q=Point(e.x+s2*nx*t,e.y+s2*ny*t)
            if walls.contains(q) or not inner.contains(q): ok=False
    print('door',dr['kind'],dr['width'],sides,'' if ok else 'WIDTH-BLOCKED')
