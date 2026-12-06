import json
from geo import *
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
L=json.load(open('layout.json'))
outline=Polygon(O); f=L['facade']
inner=outline.buffer(-f,join_style=2)
facade=outline.difference(inner)
cores=[Polygon(S1),Polygon(S2),Polygon(SH)]
wg=[]
for w in L['walls']:
    t=w['thickness']; 
    if t==0: wg.append(LineString(w['path']).buffer(0.001,cap_style=2,join_style=2))
    else: wg.append(LineString(w['path']).buffer(t/2,cap_style=2,join_style=2))
walls=unary_union(wg)
free=inner.difference(walls).difference(unary_union(cores))
parts=list(free.geoms) if isinstance(free,MultiPolygon) else [free]
lab={}
for i,l in enumerate(L['labels']):
    p=Point(l['at']); hit=[j for j,g in enumerate(parts) if g.contains(p)]
    if not hit: print('LABEL IN WALL/OUT',l)
    else:
        if hit[0] in lab: print('DUP LABEL',l, lab[hit[0]])
        lab[hit[0]]=l
units={};unl=0
fig,ax=plt.subplots(figsize=(14,16))
for j,g in enumerate(parts):
    if j not in lab:
        unl+=g.area
        if g.area>0.05: print('unlabelled',round(g.area,2),g.representative_point())
        continue
    l=lab[j]; u=l.get('unit','pub')
    units.setdefault(u,[]).append((l['type'],round(g.area,1)))
    x,y=g.exterior.xy; ax.fill(x,y,alpha=0.4,color='C%d'%(u if u!='pub' else 9))
    c=g.representative_point(); ax.text(c.x,c.y,'%s\n%.1f'%(l['type'][:4],g.area),fontsize=7,ha='center')
for u in sorted(units,key=str):
    print(u, round(sum(a for _,a in units[u]),1), units[u])
for g in [walls,facade]+cores:
    gs=g.geoms if hasattr(g,'geoms') else [g]
    for q in gs:
        x,y=q.exterior.xy; ax.fill(x,y,color='k',alpha=0.7)
covered=outline.area-unl
print('coverage',covered/outline.area, 'unlabelled',unl)
for d in L['doors']:
    p=Point(d['at']); ax.plot(p.x,p.y,'o',color='r' if d['kind']=='entrance' else 'b',ms=d['width']*8,alpha=0.6)
    if not walls.buffer(0.01).contains(p) and not facade.contains(p): print('door not in wall',d)
    # neighbours
    nb=[lab.get(j,{}).get('type','?')+str(lab.get(j,{}).get('unit','')) for j,g in enumerate(parts) if g.distance(p)<0.2]
    print('door',d['kind'],d['width'],nb)
for c in cores:
    if c.intersection(walls).area>1e-4: print('wall overlaps core', c.intersection(walls).area)
ax.set_aspect('equal'); plt.savefig('plan.png',dpi=80)
