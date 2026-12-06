import json, math
from shapely.geometry import Polygon, box, Point, LineString
from shapely.ops import unary_union
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly
from matplotlib.collections import PatchCollection

INPUT = json.load(open('/home/agent/work/input.json'))
p0=(0.34,7.0); p1=(29.23,61.33)
dx,dy=p1[0]-p0[0],p1[1]-p0[1]; L=math.hypot(dx,dy)
u=(dx/L,dy/L); v=(u[1],-u[0]); O=p0
def tl(p):
    x,y=p[0]-O[0],p[1]-O[1]; return (x*u[0]+y*u[1], x*v[0]+y*v[1])
def tg(s,t):
    return (O[0]+s*u[0]+t*v[0], O[1]+s*u[1]+t*v[1])

ol=[tl(p) for p in INPUT['outline']]
POLY=Polygon(ol)
FAC=0.3
INNER=POLY.buffer(-FAC)
CORES=[Polygon([tl(p) for p in c['polygon']]) for c in INPUT['cores']]
COREU=unary_union(CORES)
TW=0.3; TE=12.8

# ---------------- room definitions (local s,t rects) ----------------
# each room: (s0,t0,s1,t1,type)
def unit1_rooms(B=14.60):
    return [
        (10.82,0.30,15.40,4.30,'bedroom'),
        (15.40,0.30,20.00,4.30,'bedroom'),
        (10.82,4.30,20.00,5.50,'corridor'),
        (10.82,5.50,B,7.60,'kitchen'),
        (10.82,7.60,B,12.80,'living'),
        (B,5.50,18.20,8.00,'bathroom'),
        (18.20,5.50,20.00,8.00,'storeroom'),
        (B,8.00,20.00,12.80,'balcony'),
    ]
def unit1_open(B=14.60):
    return [((10.82,7.60),(B,7.60))]
def unit1_doors(B=14.60):
    return [
        ((10.82,4.90),1.0,'entrance'),
        ((13.00,4.30),0.85,'room'),
        ((17.50,4.30),0.85,'room'),
        ((16.50,5.50),0.80,'room'),
        ((19.00,5.50),0.75,'room'),
        ((12.50,5.50),1.10,'room'),
        ((B,10.50),0.90,'room'),
    ]

def map_rooms(rooms, f):
    out=[]
    for s0,t0,s1,t1,ty in rooms:
        a=f(s0,t0); b=f(s1,t1)
        out.append((min(a[0],b[0]),min(a[1],b[1]),max(a[0],b[0]),max(a[1],b[1]),ty))
    return out
def map_pt(p,f): return f(*p)

mir20=lambda s,t:(40.0-s,t)
sh3=lambda s,t:(s+20.86,t)
mir5=lambda s,t:(81.72-s,t)

ROOMS={}
OPEN=[]
DOORS=[]
ROOMS[1]=unit1_rooms(14.60); OPEN+=unit1_open(14.60); DOORS+=[(p,w,k) for p,w,k in unit1_doors(14.60)]
ROOMS[2]=map_rooms(unit1_rooms(14.60),mir20); OPEN+=[(map_pt(a,mir20),map_pt(b,mir20)) for a,b in unit1_open(14.60)]
DOORS+=[(map_pt(p,mir20),w,k) for p,w,k in unit1_doors(14.60)]
ROOMS[3]=map_rooms(unit1_rooms(14.75),sh3); OPEN+=[(map_pt(a,sh3),map_pt(b,sh3)) for a,b in unit1_open(14.75)]
DOORS+=[(map_pt(p,sh3),w,k) for p,w,k in unit1_doors(14.75)]
ROOMS[5]=map_rooms(ROOMS[3],mir5)
OPEN+=[(map_pt(map_pt(a,sh3),mir5),map_pt(map_pt(b,sh3),mir5)) for a,b in unit1_open(14.75)]
DOORS+=[(map_pt(map_pt(p,sh3),mir5),w,k) for p,w,k in unit1_doors(14.75)]

# unit0 end bottom 2.5 rooms
ROOMS[0]=[
    (-0.70,0.30,2.15,12.80,'balcony'),      # end loggia
    (2.15,0.30,8.30,4.30,'bedroom'),
    (2.15,4.30,8.30,5.50,'corridor'),
    (2.15,5.50,5.20,7.60,'kitchen'),
    (2.15,7.60,8.30,12.80,'living'),
    (5.20,5.50,8.30,7.60,'bathroom'),
]
OPEN+=[((2.15,7.60),(8.30,7.60))]
DOORS+=[
    ((8.30,4.90),1.0,'entrance'),
    ((5.00,4.30),0.85,'room'),
    ((6.50,5.50),0.80,'room'),
    ((3.50,5.50),1.10,'room'),
    ((2.15,10.00),0.90,'room'),
]
# unit4 end top 2.5 rooms: mirror of unit0, then shrink loggia to hit 73 m2
f4=lambda s,t:(60.83-s,t)
ROOMS[4]=map_rooms(ROOMS[0],f4)
OPEN+=[(map_pt(a,f4),map_pt(b,f4)) for a,b in [((2.15,7.60),(8.30,7.60))]]
DOORS+=[(map_pt(p,f4),w,k) for p,w,k in [
    ((8.30,4.90),1.0,'entrance'),
    ((5.00,4.30),0.85,'room'),
    ((6.50,5.50),0.80,'room'),
    ((3.50,5.50),1.10,'room'),
    ((2.15,10.00),0.90,'room'),
]]
# shift unit4 loggia/room boundary 58.68 -> 58.88
ROOMS[4]=[( (58.88 if abs(s0-58.68)<0.01 else s0), t0, (58.88 if abs(s1-58.68)<0.01 else s1), t1, ty) for s0,t0,s1,t1,ty in ROOMS[4]]
DOORS=[(((58.88 if abs(p[0]-58.68)<0.01 else p[0]),p[1]),w,k) for p,w,k in DOORS]
OPEN=[(((58.88 if abs(a[0]-58.68)<0.01 else a[0]),a[1]),((58.88 if abs(b[0]-58.68)<0.01 else b[0]),b[1])) for a,b in OPEN]

# ---------------- walls ----------------
WALLS=[]  # (path_local, thickness)
def addw(a,b,th): WALLS.append(([a,b],th))
# auto edges from rooms
open_set=set()
for a,b in OPEN:
    open_set.add((tuple(round(x,3) for x in a),tuple(round(x,3) for x in b)))
def is_open(a,b):
    k=(tuple(round(x,3) for x in a),tuple(round(x,3) for x in b))
    k2=(k[1],k[0])
    return k in open_set or k2 in open_set
for unit,rooms in ROOMS.items():
    for s0,t0,s1,t1,ty in rooms:
        edges=[((s0,t0),(s1,t0)),((s0,t1),(s1,t1)),((s0,t0),(s0,t1)),((s1,t0),(s1,t1))]
        for a,b in edges:
            # skip facade-coincident horizontal edges
            if abs(a[1]-b[1])<1e-6 and (abs(a[1]-TW)<0.011 or abs(a[1]-TE)<0.011):
                continue
            th=0.0 if is_open(a,b) else 0.12
            addw(a,b,th)
# global demising / stair walls th 0.2 (stair bays are recessed: t ~1.31..10.95)
for s in [8.30,10.82,29.18,31.68,50.04,52.53]:
    addw((s,1.30),(s,11.0),0.20)
addw((20.0,TW),(20.0,7.13),0.20); addw((20.0,9.29),(20.0,TE),0.20)
addw((40.86,TW),(40.86,7.08),0.20); addw((40.86,9.32),(40.86,TE),0.20)
# walls enclosing every shaft core (unit meets core -> demising wall required)
for c in INPUT['cores']:
    if c['type']!='shaft': continue
    ring=[tl(p) for p in c['polygon']]
    WALLS.append((ring+[ring[0]],0.12))

# ---------------- measure ----------------
def build_buffers():
    bs=[]
    for path,th in WALLS:
        if th<=0: continue
        ls=LineString(path)
        bs.append(ls.buffer(th/2.0, cap_style=2, join_style=2))
    return unary_union(bs)
WB=build_buffers()
net={u:0.0 for u in ROOMS}
roomreport={u:[] for u in ROOMS}
roomgeos=[]
labels=[]
for unit,rooms in ROOMS.items():
    for s0,t0,s1,t1,ty in rooms:
        R=box(s0,t0,s1,t1).intersection(INNER).difference(COREU).difference(WB)
        a=R.area
        roomgeos.append((R,ty,unit))
        roomreport[unit].append((ty,round(a,2)))
        if ty!='balcony': net[unit]+=a
        labels.append((((s0+s1)/2,(t0+t1)/2),ty,unit))
print("NET per unit:")
targets={0:71,1:82,2:82,3:83,4:73,5:82}
for uu in sorted(net):
    print(" unit%d net=%.2f target=%d  diff=%.2f"%(uu,net[uu],targets[uu],net[uu]-targets[uu]))
    print("   ",roomreport[uu])
allrooms=unary_union([g for g,_,_ in roomgeos])
uncovered=INNER.difference(allrooms).difference(COREU).difference(WB)
unlabeled=uncovered.area
print("coverage %.3f"%(1-unlabeled/POLY.area))
print("unlabeled total %.2f"%unlabeled)
if unlabeled>0.5:
    for g in (uncovered.geoms if uncovered.geom_type=='MultiPolygon' else [uncovered]):
        if g.area>0.3: print("  gap %.2f at"%g.area, tuple(round(x,2) for x in g.centroid.coords[0]))

# ---------------- render ----------------
fig,ax=plt.subplots(figsize=(18,4.5))
ax.add_patch(MPoly(ol,fill=False,ec='k',lw=2))
for c in CORES:
    ax.add_patch(MPoly(list(c.exterior.coords),fc='0.6',ec='k'))
for path,th in WALLS:
    if th<=0:
        ax.plot([p[0] for p in path],[p[1] for p in path],'b--',lw=0.5)
    else:
        b=LineString(path).buffer(th/2,cap_style=2,join_style=2)
        ax.add_patch(MPoly(list(b.exterior.coords),fc='0.2',ec='none'))
colmap={'living':'#f4a','#bedroom':'#8cf','kitchen':'#fc6','bathroom':'#9ed','corridor':'#eee','storeroom':'#ccc','balcony':'#bfb'}
for R,ty,unit in roomgeos:
    gs=R.geoms if R.geom_type=='MultiPolygon' else [R]
    for g in gs:
        if g.area>0.01:
            ax.add_patch(MPoly(list(g.exterior.coords),fc=colmap.get(ty,'#fff'),ec='none',alpha=0.5))
for (pt,ty,unit) in labels:
    ax.plot(pt[0],pt[1],'k.',ms=2)
    ax.text(pt[0],pt[1],str(unit),fontsize=5)
for (pt,w,k) in DOORS:
    ax.plot(pt[0],pt[1],'r^',ms=3)
ax.set_xlim(-2,63); ax.set_ylim(-1,14); ax.set_aspect('equal'); ax.invert_yaxis()
plt.tight_layout(); plt.savefig('/home/agent/work/plan.png',dpi=110)
print("saved plan.png")
