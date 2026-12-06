import json, math, sys
from shapely.geometry import Polygon, LineString, Point, MultiLineString
from shapely.ops import unary_union, polygonize
d=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
A=math.radians(35.2); c,s=math.cos(A),math.sin(A)
def W(p): u,v=p; return (u*c-v*s, u*s+v*c)
def L(p): x,y=p; return (x*c+y*s, -x*s+y*c)
P=Polygon(d['outline'])
FAC=0.3
clipP=P.buffer(-0.13,join_style=2)
walls=[]  # (world path, t)
def add(pts,t,clip=True):
    ls=LineString([W(p) for p in pts])
    if clip:
        g=ls.intersection(clipP)
        gs=[g] if g.geom_type=='LineString' else list(g.geoms)
        g=max(gs,key=lambda x:x.length)
        walls.append((list(g.coords),t))
    else: walls.append((list(ls.coords),t))
def H(v,u1,u2,t=0.12): add([(u1,v),(u2,v)],t)
def V(u,v1,v2,t=0.12): add([(u,v1),(u,v2)],t)
D=0.25
exec(open(sys.argv[1]).read())
# shaft rings
for co in d['cores']:
    if co['type']=='shaft':
        g=Polygon(co['polygon']).buffer(0.06,join_style=2)
        walls.append((list(g.exterior.coords),0.12))
# simulate
band=P.difference(P.buffer(-FAC,join_style=2))
solids=[band]
for pth,t in walls:
    if t>0: solids.append(LineString(pth).buffer(t/2,cap_style=2,join_style=2))
cores=[]
for co in d['cores']:
    pg=co['polygon']
    g=Polygon(pg['exterior'],pg['holes']) if isinstance(pg,dict) else Polygon(pg)
    cores.append(Polygon(g.exterior))
S=unary_union(solids+cores)
free=P.difference(S)
# zero walls split
zl=[LineString(p) for p,t in walls if t==0]
if zl:
    from shapely.ops import split
    lines=unary_union([free.boundary]+zl)
    faces=[f for f in polygonize(lines) if free.contains(f.representative_point())]
else:
    faces=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
labs=[]
for lb in labels:
    lw=W(lb['at']); labs.append(dict(lb,at=[round(lw[0],2),round(lw[1],2)]))
unit_area={}
used=set()
out=[]
for lb in labs:
    pt=Point(lb['at'])
    hit=[i for i,f in enumerate(faces) if f.contains(pt)]
    if not hit: print('LABEL IN WALL',lb); continue
    i=hit[0]
    if i in used: print('DUP',lb)
    used.add(i)
    a=faces[i].area
    out.append((lb.get('unit','pub'),lb['type'],round(a,1)))
    unit_area[lb.get('unit','pub')]=unit_area.get(lb.get('unit','pub'),0)+(0 if lb['type']=='balcony' else a)
for o in sorted(out,key=str): print(o)
for i,f in enumerate(faces):
    if i not in used and f.area>0.05: print('unlabeled',round(f.area,2),[round(x,2) for x in L(f.representative_point().coords[0])])
print({k:round(v,1) for k,v in unit_area.items()})
dd=[]
for dr in doors:
    w=W(dr[0]); dd.append({"at":[round(w[0],2),round(w[1],2)],"width":dr[1],"kind":dr[2]})
res={"facade":FAC,"walls":[{"path":[[round(x,2),round(y,2)] for x,y in p],"thickness":t} for p,t in walls],
 "labels":labs,"doors":dd}
json.dump(res,open('layout.json','w'))
# door check: door point inside some wall
for dr,dl in zip(dd,doors):
    pt=Point(dr['at'])
    ok=any(LineString(p).distance(pt)<0.02 for p,t in walls)
    if not ok: print('DOOR NOT ON WALL',dl)
