import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly
from collections import defaultdict

inp = json.load(open('/home/agent/work/input.json'))
m = 0.138
def kc(k,c):
    x=(k-m*c)/(1+m*m); y=c+m*x; return (x,y)
outline = Polygon(inp['outline'])
cores = [Polygon(c['polygon']).buffer(0) for c in inp['cores']]
coreunion = unary_union(cores)
FAC=0.3
usable = outline.buffer(-FAC, join_style=2)
free = usable.difference(coreunion)

walls=[]; labels=[]; doors=[]
def clip_line(pts):
    ls=LineString([kc(k,c) for k,c in pts]); inter=ls.intersection(outline)
    if inter.is_empty: return []
    if inter.geom_type=='LineString': return [list(inter.coords)]
    if inter.geom_type=='MultiLineString': return [list(g.coords) for g in inter.geoms]
    return []
def W(pts,t):
    for seg in clip_line(pts): walls.append({"xy":seg,"t":t})
def L(k,c,typ,u=None): labels.append({"k":k,"c":c,"type":typ,"unit":u})
def D(k,c,w,kind): doors.append({"k":k,"c":c,"w":w,"kind":kind})
def cross(c,k0,k1,t=0.12): W([(k0,c),(k1,c)],t)
def longi(k,c0,c1,t=0.12): W([(k,c0),(k,c1)],t)

cS=7.49; cS2=10.31; cM=27.35; cM2=30.15; cN=47.22; cN2=50.01
cSM=18.8; cMN=38.7
lSk=15.7; lMk=14.6; lNk=13.4
sSk=18.66; sMk=17.55; sNk=16.34

cross(cS,lSk,23.43,0.2); cross(cS2,-2,23.75,0.2)
longi(lSk,cS,cS2,0.2); longi(sSk,cS,cS2,0.2); longi(23.43,cS,8.90,0.2)
longi(23.61,8.90,10.32,0.2); longi(25.21,8.90,10.32,0.2)
cross(8.90,23.43,25.21,0.2); cross(10.32,23.43,25.21,0.2)
cross(cM,lMk,22.29,0.2); cross(cM2,-2,22.65,0.2)
longi(lMk,cM,cM2,0.2); longi(sMk,cM,cM2,0.2); longi(22.29,cM,28.74,0.2)
longi(22.65,28.74,30.16,0.2); longi(24.07,28.74,30.16,0.2)
cross(28.74,22.29,24.07,0.2); cross(30.16,22.29,24.07,0.2)
cross(cN,lNk,21.11,0.2); cross(cN2,-2,21.43,0.2)
longi(lNk,cN,cN2,0.2); longi(sNk,cN,cN2,0.2); longi(21.11,cN,48.61,0.2)
longi(21.42,48.61,50.02,0.2); longi(22.87,48.61,50.02,0.2)
cross(48.61,21.11,22.87,0.2); cross(50.02,21.11,22.87,0.2)
cross(cSM,-2,30,0.2); cross(cMN,-2,30,0.2)
# strip enclosure walls (strips become storerooms of A,C,F)
cross(cS,-2,lSk,0.12); D(12.6,cS,0.85,'room')
cross(cM,-2,lMk,0.12); D(11.8,cM,0.85,'room')
cross(cN,-2,lNk,0.2)
cross(cN2,-2,lNk,0.12); D(10.4,cN2,0.85,'room')

def unit(u,c0,c1,kL,kR,h0,h1,sk0,sk1,side,south,north,entry_c):
    if side=='S':
        cross(h0,kL,sk0); cross(h0,sk1,kR); cross(h1,kL,kR)
        longi(sk0,c0,h0); longi(sk1,c0,h0)
    else:
        cross(h1,kL,sk0); cross(h1,sk1,kR); cross(h0,kL,kR)
        longi(sk0,h1,c1); longi(sk1,h1,c1)
    for (a,b,typ) in south:
        if a>kL+0.01: longi(a,c0,h0)
        L((a+b)/2,(c0+h0)/2,typ,u); D((a+b)/2,h0,0.85,'room')
    for (a,b,typ) in north:
        if a>kL+0.01: longi(a,h1,c1)
        L((a+b)/2,(h1+c1)/2,typ,u); D((a+b)/2,h1,0.85,'room')
    L((kL+sk0)/2,(h0+h1)/2,'corridor',u)
    D((sk0+sk1)/2,entry_c,1.0,'entrance')

unit(4,10.31,18.8,9.9,22.65,13.7,14.9,16.5,17.8,'S',
     [(9.9,16.5,'living'),(17.8,22.65,'kitchen')],
     [(9.9,14.4,'bedroom'),(14.4,16.7,'bathroom'),(16.7,20.4,'bedroom'),(20.4,22.65,'storeroom')],10.31)
unit(0,30.15,38.7,8.9,21.43,33.7,34.9,15.5,16.8,'S',
     [(8.9,15.5,'living'),(16.8,21.43,'kitchen')],
     [(8.9,13.4,'bedroom'),(13.4,15.7,'bathroom'),(15.7,19.2,'bedroom'),(19.2,21.43,'storeroom')],30.15)
unit(2,38.7,47.22,8.6,21.43,42.3,43.5,14.5,15.8,'N',
     [(8.6,14.6,'living'),(14.6,18.2,'kitchen'),(18.2,21.43,'dining')],
     [(8.6,14.5,'bedroom'),(15.8,18.0,'bathroom'),(18.0,21.43,'bedroom')],47.22)
unit(1,18.8,27.35,9.9,22.65,22.6,23.8,15.0,16.3,'N',
     [(9.9,15.4,'living'),(15.4,19.0,'kitchen'),(19.0,22.65,'bedroom')],
     [(9.9,15.0,'bedroom'),(16.3,18.6,'bathroom'),(18.6,22.65,'bedroom')],27.35)
unit(3,-2.4,7.49,11.0,23.75,3.0,4.2,17.0,18.3,'N',
     [(11.0,16.4,'living'),(16.4,20.6,'kitchen'),(20.6,23.75,'bedroom')],
     [(11.0,14.8,'bedroom'),(14.8,17.0,'bathroom'),(18.3,23.75,'bedroom')],7.49)
unit(5,50.01,60.5,7.6,20.27,54.3,55.5,14.0,15.3,'S',
     [(7.6,14.0,'living'),(15.3,17.3,'kitchen'),(17.3,20.27,'bedroom')],
     [(7.6,12.8,'bedroom'),(12.8,15.1,'bathroom'),(15.1,20.27,'bedroom')],50.01)

# recessed balconies in left-facade notches (excluded from net)
def balcony(u,bk,ca,cb,kout):
    cross(ca,kout,bk,0.15); cross(cb,kout,bk,0.15); longi(bk,ca,cb,0.15)
    D(bk,(ca+cb)/2,0.8,'room'); L(bk-0.35,(ca+cb)/2,'balcony',u)
balcony(0,11.0,31.0,35.8,7.5)
balcony(2,10.9,42.4,47.1,7.5)
balcony(5,9.6,50.6,54.2,6.5)
# open dining hall east of entry stub (zero-thickness = open plan)
for (u,h0,h1,kR,sk1) in [(0,33.7,34.9,21.43,16.8),(1,22.6,23.8,22.65,16.3),(4,13.7,14.9,22.65,17.8),(5,54.3,55.5,20.27,15.3),(3,3.0,4.2,23.75,18.3)]:
    sp=max(17.6,sk1+0.4)
    longi(sp,h0,h1,0.0); L((sp+kR)/2,(h0+h1)/2,'dining',u)

L(12.6,8.9,'storeroom',3); L(11.8,28.7,'storeroom',1); L(10.4,48.6,'storeroom',5)
L(17.1,8.9,'corridor'); L(16.0,28.7,'corridor'); L(14.8,48.6,'corridor')

def band(w):
    t=w["t"] if w["t"]>0 else 0.002
    return LineString(w["xy"]).buffer(t/2.0,cap_style=2,join_style=2)
wallunion=unary_union([b for b in (band(w) for w in walls) if b])
rooms_geom=free.difference(wallunion)
comps=[rooms_geom] if rooms_geom.geom_type=='Polygon' else list(rooms_geom.geoms)
results=[]; unlabeled=[]
for comp in comps:
    if comp.area<0.05: continue
    lb=None
    for l in labels:
        if comp.contains(Point(kc(l["k"],l["c"]))): lb=l;break
    if lb is None: unlabeled.append(comp)
    else: results.append((lb,comp.area))
unit_area=defaultdict(float); unit_rooms=defaultdict(list)
print("=== ROOMS ===")
for lb,a in sorted(results,key=lambda r:(str(r[0]['unit']),r[0]['type'])):
    print(f"u{lb['unit']} {lb['type']:9s} {a:6.2f}")
    if lb['unit'] is not None:
        unit_rooms[lb['unit']].append((lb['type'],round(a,1)))
        if lb['type']!='balcony': unit_area[lb['unit']]+=a
targets={0:81,1:100,2:81,3:107,4:88,5:101}
print("=== NET ===")
for u in sorted(targets):
    print(f"u{u}: {unit_area[u]:6.2f}/{targets[u]} {100*(unit_area[u]-targets[u])/targets[u]:+5.1f}% {unit_rooms[u]}")
print("public",round(sum(a for lb,a in results if lb['unit'] is None),2),"unlabeled",len(unlabeled),round(sum(c.area for c in unlabeled),2))
print("coverage",round((outline.area-sum(c.area for c in unlabeled))/outline.area,4))

fig,ax=plt.subplots(figsize=(10,22))
ax.add_patch(MPoly(list(outline.exterior.coords),closed=True,fill=False,ec='k',lw=2))
for c in cores: ax.add_patch(MPoly(list(c.exterior.coords),closed=True,fc='0.6',ec='k'))
for w in walls:
    xs=[p[0] for p in w["xy"]]; ys=[p[1] for p in w["xy"]]; ax.plot(xs,ys,'-',color='saddlebrown',lw=max(0.5,w["t"]*12))
for lb,a in results:
    p=kc(lb["k"],lb["c"]); ax.text(p[0],p[1],f"{lb['type'][:4]}{a:.0f}",ha='center',va='center',fontsize=6,color='blue' if lb['unit'] is not None else 'green')
for comp in unlabeled: ax.add_patch(MPoly(list(comp.exterior.coords),closed=True,fc='red',alpha=0.4))
for d in doors:
    p=kc(d["k"],d["c"]); ax.plot(p[0],p[1],'go',ms=3)
ax.set_aspect('equal'); ax.autoscale(); plt.tight_layout(); plt.savefig('/home/agent/work/plan.png',dpi=110)
out={"facade":FAC,
 "walls":[{"path":[[round(x,2),round(y,2)] for x,y in w["xy"]],"thickness":w["t"]} for w in walls],
 "labels":[{"at":[round(kc(l["k"],l["c"])[0],2),round(kc(l["k"],l["c"])[1],2)],"type":l["type"],**({"unit":l["unit"]} if l["unit"] is not None else {})} for l in labels],
 "doors":[{"at":[round(kc(d["k"],d["c"])[0],2),round(kc(d["k"],d["c"])[1],2)],"width":d["w"],"kind":d["kind"]} for d in doors]}
json.dump(out,open('/home/agent/work/layout.json','w'),indent=1)
print("wrote layout.json walls",len(walls))
