import json,math
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union, polygonize
src=open('a.py').read()
exec(src.split("print(math")[0]); exec("SH="+src.split("SH=")[1].split("for s in SH")[0])
c,s=math.cos(a),math.sin(a)
def G(p): u,v=p; return [round(c*u-s*v,2), round(s*u+c*v,2)]
def Lf(p): return (c*p[0]+s*p[1], -s*p[0]+c*p[1])
F=0.4
OP=Polygon(O); MID=OP.buffer(-F/2,join_style=2)
walls=[]
def ext(p,q):
    # extend segment p->q (global) beyond q to MID boundary
    dx,dy=q[0]-p[0],q[1]-p[1]; n=math.hypot(dx,dy); dx/=n;dy/=n
    ln=LineString([p,(q[0]+dx*4,q[1]+dy*4)])
    inter=ln.intersection(MID.exterior)
    pts=[inter] if inter.geom_type=='Point' else list(inter.geoms)
    best=min(pts,key=lambda t:Point(p).distance(t))
    return [round(best.x,2),round(best.y,2)]
def W(pts,t=0.15,f0=False,f1=False):
    g=[G(p) for p in pts]
    if f1: g[-1]=ext(g[-2],g[-1])
    if f0: g[0]=ext(g[1],g[0])
    walls.append({"path":g,"thickness":t})
def Wg(g,t): walls.append({"path":g,"thickness":t})
# stair walls (global)
st=Polygon(ST)
def stairwall(p,q,side,t=0.25):
    ln=LineString([p,q]); o=ln.offset_curve(side*t/2)
    cs=list(o.coords); a_,b_=cs[0],cs[-1]
    A=ext(b_,a_); B=ext(a_,b_); Wg([A,B],t)
stairwall((13.95,5.66),(10.35,13.4),1)  # west edge
stairwall((16.29,6.74),(12.69,14.48),-1)
# check which side
for sh in SH:
    r=Polygon(sh).buffer(0.1,join_style=2)
    Wg([[round(x,2),round(y,2)] for x,y in list(r.exterior.coords)],0.2)
# ---- WEST unit (local)
W([(10.4,2.4),(14.9,2.4)])            # bedroom north wall
W([(10.4,4.8),(10.4,-1.5)],f1=True)     # bedroom west + hall west
W([(10.4,4.8),(14.9,4.8)])            # hall north
W([(11.4,4.8),(11.4,7.6)],f1=True)
W([(12.6,4.8),(12.6,7.6)],f1=True)
W([(8.0,-1.5),(8.0,2.2)],0.25,f0=True)  # loggia
W([(8.0,2.2),(3.0,2.2)],0.25,f1=True)
W([(8.0,4.8),(10.4,4.8)],0); W([(8.0,4.8),(8.0,7.6)],0,f1=True)
# ---- EAST unit
W([(17.5,5.37),(19.2,5.37)]); W([(19.2,5.37),(19.2,7.6)],f1=True)
W([(20.3,5.2),(20.3,7.6)],f1=True)
W([(17.5,1.0),(20.4,1.0)]); W([(20.4,2.3),(20.4,-1.5)],f1=True)
W([(20.4,2.3),(28.2,2.3)])
W([(23.3,3.6),(23.3,7.6)],f1=True)
W([(23.3,3.6),(31.2,3.6)])
W([(27.0,3.6),(27.0,7.6)],f1=True)
W([(31.2,3.6),(31.2,7.6)],f1=True)
W([(24.3,2.3),(24.3,-1.5)],f1=True)
W([(28.2,3.6),(28.2,-1.5)],f1=True)
W([(33.0,-1.9),(33.0,1.6)],0.25,f0=True); W([(33.0,1.6),(39,1.6)],0.25,f1=True)
W([(31.2,4.6),(34.8,4.6)],0); W([(34.8,4.6),(34.8,7.6)],0,f1=True)
labels=[]
def Lb(p,t,u=None):
    d={"at":G(p),"type":t}
    if u is not None: d["unit"]=u
    labels.append(d)
Lb((5.5,4.0),'living',0); Lb((9.8,6.2),'kitchen',0); Lb((12.5,0.5),'bedroom',0)
Lb((13.7,6.0),'bathroom',0); Lb((12.0,6.5),'storeroom',0); Lb((12.5,3.6),'corridor',0)
Lb((5.5,0.5),'balcony',0)
Lb((19.0,3.0),'corridor',1); Lb((18.5,6.4),'storeroom',1); Lb((21.8,6.5),'bathroom',1)
Lb((19.1,-0.1),'bathroom',1); Lb((22.3,0.5),'bedroom',1); Lb((26.2,0.5),'bedroom',1)
Lb((25.1,5.5),'bedroom',1); Lb((29.1,5.5),'bedroom',1); Lb((33.0,6.0),'kitchen',1)
Lb((31.0,1.0),'living',1); Lb((35.6,0.0),'balcony',1)
doors=[]
def D(p,w=0.8,k='room'):
    P=Point(G(p)); best=None
    for wl in walls:
        if wl['thickness']<=0: continue
        ln=LineString(wl['path']); dd=ln.distance(P)
        if best is None or dd<best[0]: best=(dd,ln.interpolate(ln.project(P)))
    doors.append({"at":[round(best[1].x,2),round(best[1].y,2)],"width":w,"kind":k})
D((14.95,3.6),1.0,'entrance'); D((12.8,2.4)); D((10.4,3.6),0.9); D((13.7,4.8)); D((12.0,4.8),0.7)
D((8.0,1.0),0.9)
D((17.75,3.0),1.0,'entrance'); D((18.6,5.37),0.7); D((20.3,6.6)); D((19.2,1.0)); D((22.3,2.3)); D((25.0,2.3))
D((25.0,3.6)); D((27.6,3.6)); D((28.2,3.0),0.9); D((35.6,1.6),0.9)
out={"facade":F,"walls":walls,"labels":labels,"doors":doors}
json.dump(out,open('layout.json','w'))
# ---- evaluate
inner=OP.buffer(-F,join_style=2)
wb=[]
for w in walls:
    if w['thickness']>0: wb.append(LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2))
cores=[Polygon(p) for p in SH]+[st]
lines=[LineString(w['path']) for w in walls if w['thickness']==0]
free=inner.difference(unary_union(wb+cores))
# split by zero lines
from shapely.ops import split
geoms=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
cut=unary_union([g.boundary for g in geoms]+lines)
polys=[p for p in polygonize(cut) if free.buffer(1e-6).contains(p.representative_point())]
tot={}
used=set()
for l in labels:
    pt=Point(l['at']); hit=[i for i,p in enumerate(polys) if p.contains(pt)]
    ar=polys[hit[0]].area if hit else None
    if hit: used.add(hit[0])
    print(l['type'],l.get('unit'),hit,round(ar,1) if ar else None)
    if ar and l['type']!='balcony' and l.get('unit') is not None: tot[l['unit']]=tot.get(l['unit'],0)+ar
print(tot)
for i,p in enumerate(polys):
    if i not in used and p.area>0.05: print('unlabeled',i,round(p.area,2),[round(x,1) for x in Lf(p.centroid.coords[0])])
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig,ax=plt.subplots(figsize=(16,9))
for i,p in enumerate(polys):
    x,y=p.exterior.xy; ax.fill(x,y,alpha=0.3)
for g in wb+[OP.difference(inner)]+cores:
    for gg in (g.geoms if hasattr(g,'geoms') else [g]):
        x,y=gg.exterior.xy; ax.fill(x,y,color='k')
for l in labels: ax.text(*l['at'],l['type'][:4]+str(l.get('unit','')),fontsize=7,ha='center')
for d in doors: ax.plot(*d['at'],'ro' if d['kind']=='entrance' else 'go',ms=5)
ax.set_aspect('equal'); plt.savefig('p.png',dpi=80,bbox_inches='tight')
