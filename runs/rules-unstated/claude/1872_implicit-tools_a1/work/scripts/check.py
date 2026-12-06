import json, sys
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
inp=json.load(open('/home/agent/work/inp.json')); L=json.load(open('/home/agent/work/layout.json'))
outl=Polygon(inp['outline'])
f=L['facade']
inner=outl.buffer(-f,join_style=2)
cores=[]
for c in inp['cores']:
    p=c['polygon']; cores.append((c['type'],Polygon(p) if isinstance(p,list) else Polygon(p['exterior'],p['holes'])))
wb=[]
for w in L['walls']:
    t=max(w['thickness'],0.004)
    wb.append(LineString(w['path']).buffer(t/2,cap_style=2 if False else 2,join_style=2) if False else LineString(w['path']).buffer(t/2,cap_style=3*0+2,join_style=2))
# flat caps: cap_style=2
wall_u=unary_union(wb)
core_u=unary_union([c for _,c in cores])
free=inner.difference(wall_u).difference(core_u)
polys=list(free.geoms) if hasattr(free,'geoms') else [free]
res={}
for lab in L['labels']:
    pt=Point(lab['at']); hit=[p for p in polys if p.contains(pt)]
    if not hit: print('LABEL IN NOTHING',lab); continue
    res.setdefault(id(hit[0]),(hit[0],[]))[1].append(lab)
units={}
for k,(p,labs) in res.items():
    if len(labs)>1: print('MULTI LABEL',labs)
    lab=labs[0]; units.setdefault(lab.get('unit','pub'),[]).append((lab['type'],round(p.area,2)))
for u in sorted(units,key=str):
    print(u, round(sum(a for _,a in units[u]),1), units[u])
unl=[p for p in polys if all(id(p)!=k for k in res)]
print('unlabelled', len(unl), round(sum(p.area for p in unl),2), [round(p.area,2) for p in unl if p.area>0.05])
# doors: check each door touches two spaces
for dd in L['doors']:
    pt=Point(dd['at'])
    near=[p for p in polys if p.distance(pt)<0.3 and any(p.contains(Point(l['at'])) for l in L['labels'])]
    cn=[t for t,c in cores if c.distance(pt)<0.3]
    names=[]
    for p in near:
        for l in L['labels']:
            if p.contains(Point(l['at'])): names.append((l['type'],l.get('unit')))
    if len(names)+len(cn)<2: print('DOOR?',dd,names,cn)
labeled=unary_union([p for k,(p,_) in res.items()])
cov=(labeled.area+wall_u.intersection(outl).area+ (outl.area-inner.area) + core_u.area)/outl.area
print('coverage approx',round(cov,3))
fig,ax=plt.subplots(figsize=(22,22))
ax.plot(*outl.exterior.xy,'k')
for g in [wall_u]:
    for p in (g.geoms if hasattr(g,'geoms') else [g]): ax.fill(*p.exterior.xy,color='gray')
for t,c in cores: ax.fill(*c.exterior.xy,color='red' if t=='shaft' else 'orange')
cols={'living':'#9f9','kitchen':'#ff9','bedroom':'#9cf','bathroom':'#c9f','corridor':'#fcc','storeroom':'#ccc','dining':'#fc9'}
for k,(p,labs) in res.items():
    ax.fill(*p.exterior.xy,color=cols[labs[0]['type']],alpha=0.6)
    c=p.representative_point(); ax.text(c.x,c.y,f"{labs[0]['type'][:3]}{labs[0].get('unit','')}\n{p.area:.1f}",fontsize=8,ha='center')
for p in unl: ax.fill(*p.exterior.xy,color='black')
for dd in L['doors']:
    ax.plot(*dd['at'],'o',color='blue' if dd['kind']=='room' else 'green',ms=6)
ax.set_aspect('equal'); plt.savefig('/home/agent/work/plan.png',dpi=60,bbox_inches='tight')
