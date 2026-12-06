import json, math
from geo import *
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt

F=0.4
W=[]; L=[]; D=[]
def w(pts,t): W.append((pts,t))
def lab(p,t,u=None): L.append((p,t,u))
def door(p,wd,k='room'): D.append((p,wd,k))
exec(open('plan.py').read())

def r2(p): return [round(p[0],2),round(p[1],2)]
out={"facade":F,"walls":[{"path":[r2(toG(p)) for p in pts],"thickness":t} for pts,t in W],
 "labels":[dict(at=r2(toG(p)),type=t,**({"unit":u} if u is not None else {})) for p,t,u in L],
 "doors":[{"at":r2(toG(p)),"width":wd,"kind":k} for p,wd,k in D]}
json.dump(out,open('layout.json','w'))

# simulate in global coords
OP=Polygon(O)
inner=OP.buffer(-F,join_style=2)
band=OP.difference(inner)
walls=[]
for wl in out['walls']:
    ls=LineString(wl['path'])
    if wl['thickness']>0: walls.append(ls.buffer(wl['thickness']/2,cap_style=2,join_style=2))
    else: walls.append(ls.buffer(0.001,cap_style=2,join_style=2))
cores=[Polygon(c) for _,c in CORES]
solid=unary_union(walls+cores+[band])
free=OP.difference(solid)
geoms=list(free.geoms) if hasattr(free,'geoms') else [free]
area={}
fig,ax=plt.subplots(figsize=(13,15))
used=0
names={}
for g in geoms:
    labs=[l for l in out['labels'] if g.contains(Point(l['at']))]
    if len(labs)!=1:
        if g.area>0.05: print('space with',len(labs),'labels area',round(g.area,2),g.representative_point())
        continue
    l=labs[0];u=l.get('unit','P')
    area.setdefault(u,0);area[u]+=g.area; used+=g.area
    print(u,l['type'],round(g.area,2), 'min width~', round(g.area/ (g.length/2),2))
    xs,ys=g.exterior.xy;ax.fill(xs,ys,alpha=.3,color={0:'C0',1:'C1','P':'C2'}[u])
    c=g.representative_point();ax.text(c.x,c.y,f"{l['type']}\n{g.area:.1f}",fontsize=8,ha='center')
for l in out['labels']:
    if not any(g.contains(Point(l['at'])) for g in geoms): print('LABEL IN WALL',l)
print({k:round(v,1) for k,v in area.items()})
tot=used+sum(c.area for c in cores)+unary_union(walls+[band]).intersection(OP).area
print('coverage',round(tot/OP.area,3))
for s in [solid]:
    for gg in (s.geoms if hasattr(s,'geoms') else [s]):
        xs,ys=gg.exterior.xy;ax.fill(xs,ys,color='k',alpha=.7)
        for h in gg.interiors:
            xs,ys=h.xy;ax.plot(xs,ys,'k',lw=.5)
for c in cores:
    xs,ys=c.exterior.xy;ax.fill(xs,ys,color='r',alpha=.6)
for d in out['doors']:
    ax.plot(*d['at'],'o',color='lime' if d['kind']=='room' else 'm',ms=8)
ax.set_aspect('equal');plt.savefig('plan.png',dpi=60)
