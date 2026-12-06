import json
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
D=json.load(open('/home/agent/work/tools/input.json'))
A=json.load(open('/home/agent/work/layout.json'))
O=Polygon(D['outline']); F=A['facade']
inner=O.buffer(-F,join_style=2)
ws=[]
for w in A['walls']:
    ls=LineString(w['path']); t=max(w['thickness'],0.002)
    ws.append(ls.buffer(t/2,cap_style=2,join_style=2))
cores=[Polygon(c['polygon']) for c in D['cores']]
free=inner.difference(unary_union(ws)).difference(unary_union(cores))
parts=list(getattr(free,'geoms',[free]))
units={}
used=set()
for l in A['labels']:
    p=Point(l['at']); hit=[i for i,g in enumerate(parts) if g.contains(p)]
    if not hit: print('LABEL MISS',l); continue
    i=hit[0]
    if i in used: print('DUP',l)
    used.add(i)
    g=parts[i]
    print(f"{l['type']:10s} u={l.get('unit')} area={g.area:6.2f} bbox={[round(v,2) for v in g.bounds]}")
    units.setdefault(l.get('unit'),0); units[l.get('unit')]+=g.area
for i,g in enumerate(parts):
    if i not in used and g.area>0.05: print('UNLABELED',round(g.area,2),[round(v,2) for v in g.bounds])
print({k:round(v,1) for k,v in units.items()})
for c in cores:
    for i in used:
        if parts[i].distance(c)<0.005: print('touch core', [round(v,2) for v in parts[i].bounds])
import sys; sys.exit()
fig,ax=plt.subplots(figsize=(9,18))
for g in parts:
    x,y=g.exterior.xy; ax.fill(x,y,alpha=0.3)
for c in cores:
    x,y=c.exterior.xy; ax.fill(x,y,color='k')
x,y=O.exterior.xy; ax.plot(x,y,'k')
for l in A['labels']: ax.text(*l['at'],l['type'][:4]+str(l.get('unit','')),fontsize=7)
for d in A['doors']: ax.plot(*d['at'],'ro' if d['kind']=='entrance' else 'g^')
ax.set_aspect('equal'); plt.savefig('/home/agent/work/tools/plan.png',dpi=70)
