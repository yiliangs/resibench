import sys
exec(open(sys.argv[1]).read())
OL=[toL(p) for p in O]
op=Polygon(OL)
inner=op.buffer(-F,join_style=2)
band=op.difference(inner)
cores=[Polygon([toL(p) for p in P]) for P in (stair,shaft)]
wallpolys=[LineString(p).buffer(t/2,cap_style=2,join_style=2) for p,t in W if t>0]
solid=unary_union([band]+wallpolys+cores)
free=op.difference(solid)
lines=[LineString(p) for p,t in W if t==0]
# split free by zero lines
from shapely.ops import split
faces=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
for ln in lines:
    nf=[]
    for f in faces:
        try: nf+=list(split(f,ln.buffer(0.001)).geoms) if False else list(split(f,ln).geoms)
        except Exception: nf.append(f)
    faces=nf
tot={}
used=set()
for at,typ,u in L:
    pt=Point(at); hit=[i for i,f in enumerate(faces) if f.contains(pt)]
    if not hit: print('LABEL MISS',at,typ,u); continue
    i=hit[0]
    if i in used: print('DUP',at,typ)
    used.add(i); a=faces[i].area
    print(f'{typ:10s} u{u} {a:6.2f}  bounds {[round(b,2) for b in faces[i].bounds]}')
    if typ!='balcony' and u is not None: tot[u]=tot.get(u,0)+a
for i,f in enumerate(faces):
    if i not in used and f.area>0.01: print('UNLABELLED',round(f.area,3),[round(b,2) for b in f.bounds])
print(tot)
cov=(solid.area+sum(faces[i].area for i in used))/op.area
print('coverage',cov, op.area)
# plot
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig,ax=plt.subplots(figsize=(9,16))
def fill(g,c):
    gs=g.geoms if hasattr(g,'geoms') else [g]
    for q in gs: ax.fill(*q.exterior.xy,color=c)
[ax.fill(*f.exterior.xy,alpha=0.5) for i,f in enumerate(faces) if i in used]
ax.plot(*op.exterior.xy,'k')
for at,typ,u in L: ax.text(at[0],at[1],f'{typ[:4]}{"" if u is None else u}',fontsize=8,ha='center')
for at,wd,k in D: ax.plot(*at,'o',color='r' if k=='entrance' else 'g')
for ln in lines: ax.plot(*ln.xy,'b--')
ax.set_aspect('equal'); plt.savefig('p1.png',dpi=60)
# output global
out={"facade":F,"walls":[{"path":[list(toG(p)) for p in pth],"thickness":t} for pth,t in W],
 "labels":[dict(at=list(toG(a)),type=t,**({} if u is None else {"unit":u})) for a,t,u in L],
 "doors":[{"at":list(toG(a)),"width":wd,"kind":k} for a,wd,k in D]}
json.dump(out,open('layout.json','w'))
