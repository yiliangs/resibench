import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from common import to_xy, to_ab, OUTLINE, CORES, FACADE, simulate, unit_net

def rect(a0,b0,a1,b1):
    return [(a0,b0),(a1,b0),(a1,b1),(a0,b1)]

# ---------------- parameters ----------------
COR1 = 9.72
C1   = 4.17          # u0/u6 split
DS   = 1.40          # u4 entrance strip depth
A1   = 17.00         # u5/u4
A2   = 22.05         # u4/u7
B1   = 35.40         # u1/C3
B2   = 41.70         # u2/u3
JOG  = 38.35
SBL  = 9.72          # C3 lower wall left wing
SBR  = 11.49         # right wing
COR4 = 11.19

# ---------------- regions (owner: unit int or None public) ----------------
REGIONS = []
def REG(poly, owner):
    REGIONS.append((poly, owner)); return len(REGIONS)-1
REG(rect(0,COR1,8.34,12.3), None)                 # pub corridor 1
REG(rect(0,0,C1,COR1), 0)
REG(rect(C1,0,8.34,COR1), 6)
REG([(8.34,0),(10.90,0),(10.90,6.47),(9.37,6.47),(9.33,6.10),(8.34,6.10)], None)  # hall1
REG(rect(10.90,DS,A1,12.3), 5)
REG(rect(10.90,0,A1,DS)+[], 4)                    # u4 strip (rect)
REGIONS[-1] = (rect(10.90,0,A1,DS), 4)
REG(rect(A1,0,A2,12.3), 4)                       # u4 main
REG(rect(A2,0,27.39,12.3), 7)
REG([(27.39,0),(29.78,0),(29.78,6.35),(28.5,6.35),(28.37,6.06),(27.39,6.06)], 1)  # pocket2
REG(rect(29.78,0,B1,12.3), 1)
REG([(B1,SBL),(39.5,SBL),(39.5,SBR),(46.48,SBR),(46.48,13.0),(JOG,13.0),(JOG,11.3),(B1,11.3)], None)  # C3
REG([(B1,0),(B2,0),(B2,SBR),(JOG,SBR),(JOG,SBL),(B1,SBL)], 2)
REG(rect(B2,0,46.48,SBR), 3)
REG([(46.48,1.8),(48.88,1.8),(48.88,7.94),(47.85,7.94),(47.81,8.33),(46.48,8.33)], 3)  # pocket3
REG(rect(48.88,COR4,57.4,13.9), None)             # pub corridor 4
REG(rect(48.88,1.8,57.4,COR4), 8)

# ---------------- rooms tile each unit region ----------------
ROOMS = []; OPEN = []
def R(poly, typ, unit):
    ROOMS.append(dict(poly=poly, type=typ, unit=unit)); return len(ROOMS)-1
def op(i,j): OPEN.append((i,j))

# hall1 public (pocket1)
R([(8.34,0),(10.90,0),(10.90,6.47),(9.37,6.47),(9.33,6.10),(8.34,6.10)],'corridor',None)
# public corridor 1 (gap1 top)
R(rect(0,COR1,8.34,12.3),'corridor',None)
# public corridor C3 (gap3 top, stepped)
R([(B1,SBL),(39.5,SBL),(39.5,SBR),(46.48,SBR),(46.48,13.0),(JOG,13.0),(JOG,11.3),(B1,11.3)],'corridor',None)
# public corridor 4 (gap4 top)
R(rect(48.88,COR4,57.4,13.9),'corridor',None)

# u0 / u6 (1.5 room)
def small(x0, unit):
    h=R(rect(x0+2.9,6.9,x0+4.17,COR1),'corridor',unit)
    b=R(rect(x0+2.9,4.0,x0+4.17,6.9),'bathroom',unit)
    s=R(rect(x0+2.9,0,x0+4.17,4.0),'storeroom',unit)
    l=R(rect(x0,4.0,x0+2.9,COR1),'living',unit)
    k=R(rect(x0,0,x0+2.9,4.0),'kitchen',unit)
    op(l,k)
small(0,0); small(C1,6)

# u5 (2.5 = 55)
R(rect(14.6,6.0,A1,12.3),'bedroom',5)
R(rect(10.90,6.0,14.6,12.3),'living',5)
R(rect(14.6,DS,A1,6.0),'kitchen',5)
R(rect(10.90,DS,12.5,4.0),'bathroom',5)
R(rect(12.5,DS,14.6,6.0),'corridor',5)
R(rect(10.90,4.0,12.5,6.0),'corridor',5)
# u4 (2.5 = 51) strip + main
R(rect(10.90,0,A1,DS),'corridor',4)
R(rect(A1,5.0,19.5,12.3),'living',4)
R(rect(A1,0,19.5,5.0),'kitchen',4)
R(rect(19.5,0,A2,5.5),'bedroom',4)
R(rect(19.5,5.5,A2,7.6),'bathroom',4)
R(rect(19.5,7.6,A2,12.3),'corridor',4)
# u7 (2.5 = 49)
R(rect(A2,6.5,25.0,12.3),'living',7)
R(rect(A2,0,25.0,6.5),'kitchen',7)
R(rect(25.0,0,27.39,6.5),'bedroom',7)
R(rect(25.0,6.5,27.39,8.6),'bathroom',7)
R(rect(25.0,8.6,27.39,12.3),'corridor',7)
# u1 (3.5 = 66)
R([(27.39,0),(29.78,0),(29.78,6.35),(28.5,6.35),(28.37,6.06),(27.39,6.06)],'corridor',1)
R(rect(29.78,0,32.6,6.8),'living',1)
R(rect(32.6,0,B1,4.0),'kitchen',1)
R(rect(29.78,6.8,32.6,12.3),'bedroom',1)
R(rect(32.6,6.8,B1,12.3),'bedroom',1)
R(rect(32.6,4.0,B1,5.6),'bathroom',1)
R(rect(32.6,5.6,B1,6.8),'corridor',1)
# u2 (2.5 = 55) stepped
R(rect(B1,0,38.9,5.5),'kitchen',2)
R(rect(38.9,0,B2,6.5),'bedroom',2)
R(rect(B1,5.5,38.9,7.8),'bathroom',2)
R(rect(38.9,6.5,B2,8.0),'corridor',2)
R([(B1,7.8),(38.9,7.8),(38.9,8.0),(B2,8.0),(B2,SBR),(39.5,SBR),(39.5,SBL),(B1,SBL)],'living',2)
# u3 (2.5 = 51)
R([(46.48,1.8),(48.88,1.8),(48.88,7.94),(47.85,7.94),(47.81,8.33),(46.48,8.33)],'corridor',3)
R(rect(43.6,0,46.48,7.4),'bedroom',3)
R(rect(B2,0,43.6,7.4),'kitchen',3)
R(rect(B2,7.4,44.8,SBR),'living',3)
R(rect(44.8,7.4,46.48,10.0),'bathroom',3)
R(rect(44.8,10.0,46.48,SBR),'corridor',3)
# u8 (3.5 = 66)
R(rect(48.88,7.5,50.4,COR4),'corridor',8)
R(rect(50.4,7.5,53.0,COR4),'kitchen',8)
R(rect(53.0,5.6,57.4,COR4),'living',8)
R(rect(53.0,1.8,57.4,5.6),'bedroom',8)
R(rect(50.4,1.8,53.0,7.5),'bedroom',8)
R(rect(48.88,4.6,50.4,7.5),'bathroom',8)
R(rect(48.88,1.8,50.4,4.6),'storeroom',8)

# ---------------- wall derivation ----------------
def edges_of(poly):
    out=[]; n=len(poly)
    for i in range(n):
        a=poly[i]; b=poly[(i+1)%n]
        if a!=b: out.append((a,b))
    return out

def split_all(segs):
    xs=sorted({p[0] for s in segs for p in s}); ys=sorted({p[1] for s in segs for p in s})
    res=[]
    for a,b in segs:
        if abs(a[0]-b[0])<1e-9:
            x=a[0]; y0,y1=sorted([a[1],b[1]])
            pts=sorted(set([y0,y1]+[y for y in ys if y0-1e-9<y<y1+1e-9]))
            res+= [((x,pts[i]),(x,pts[i+1])) for i in range(len(pts)-1)]
        elif abs(a[1]-b[1])<1e-9:
            y=a[1]; x0,x1=sorted([a[0],b[0]])
            pts=sorted(set([x0,x1]+[x for x in xs if x0-1e-9<x<x1+1e-9]))
            res+= [((pts[i],y),(pts[i+1],y)) for i in range(len(pts)-1)]
        else:
            res.append((a,b))
    return res

def classify(segs, polys, owners):
    core_ab=[Polygon([to_ab(p) for p in c.exterior.coords]) for c in CORES]
    out=[]
    for a,b in segs:
        mx,my=(a[0]+b[0])/2,(a[1]+b[1])/2
        if abs(a[0]-b[0])<1e-9:
            p1=(mx-0.04,my); p2=(mx+0.04,my)
        else:
            p1=(mx,my-0.04); p2=(mx,my+0.04)
        def own(pt):
            for i,p in enumerate(polys):
                if p.contains(Point(pt)): return owners[i]
            for c in core_ab:
                if c.contains(Point(pt)): return 'core'
            return 'ext'
        o1,o2=own(p1),own(p2)
        out.append((a,b,o1,o2))
    return out

def merge(walls):
    from collections import defaultdict
    g=defaultdict(list)
    for a,b,t in walls:
        if abs(a[0]-b[0])<1e-9: g[('v',round(a[0],5),t)].append((min(a[1],b[1]),max(a[1],b[1])))
        elif abs(a[1]-b[1])<1e-9: g[('h',round(a[1],5),t)].append((min(a[0],b[0]),max(a[0],b[0])))
        else: g[('d',a,b,t)].append(None)
    out=[]
    for k,ivs in g.items():
        if k[0]=='d': out.append((k[1],k[2],k[3])); continue
        ivs=sorted(ivs); m=[]
        for s,e in ivs:
            if m and s<=m[-1][1]+1e-6: m[-1][1]=max(m[-1][1],e)
            else: m.append([s,e])
        for s,e in m:
            out.append(((k[1],s),(k[1],e),k[2]) if k[0]=='v' else ((s,k[1]),(e,k[1]),k[2]))
    return out

# boundary walls from regions
rp=[Polygon(p) for p,o in REGIONS]; ro=[o for p,o in REGIONS]
bsegs=split_all([e for p,o in REGIONS for e in edges_of(p)])
uniq={}
for a,b in bsegs: uniq[tuple(sorted([a,b]))]=(a,b)
INNER_AB = Polygon([to_ab(p) for p in OUTLINE.buffer(-FACADE,join_style=2).exterior.coords])
def overshoot(a,b):
    import math as _m
    dx,dy=b[0]-a[0],b[1]-a[1]; L=_m.hypot(dx,dy)
    if L<1e-9: return a,b
    ux,uy=dx/L,dy/L
    na,nb=a,b
    bnd=INNER_AB.boundary
    if bnd.distance(Point(a))<0.06: na=(a[0]-0.35*ux,a[1]-0.35*uy)
    if bnd.distance(Point(b))<0.06: nb=(b[0]+0.35*ux,b[1]+0.35*uy)
    return na,nb
bw=[]
for a,b,o1,o2 in classify(list(uniq.values()), rp, ro):
    if 'ext' in (o1,o2): continue
    if o1==o2: continue
    a,b=overshoot(a,b)
    bw.append((a,b,0.15))
# internal room walls: global split, unique segments, classify by adjacent rooms
mp=[Polygon(r['poly']) for r in ROOMS]; mo=[r['unit'] for r in ROOMS]
openset={tuple(sorted(p)) for p in OPEN}
core_ab=[Polygon([to_ab(p) for p in c.exterior.coords]) for c in CORES]
def room_at(pt):
    for i,p in enumerate(mp):
        if p.contains(Point(pt)): return i
    return None
def side_kind(pt):
    i=room_at(pt)
    if i is not None: return ('room',i)
    for c in core_ab:
        if c.contains(Point(pt)): return ('core',None)
    return ('ext',None)
rsegs=split_all([e for r in ROOMS for e in edges_of(r['poly'])])
uniq2={}
for a,b in rsegs: uniq2[tuple(sorted([a,b]))]=(a,b)
iw=[]
for a,b in uniq2.values():
    mx,my=(a[0]+b[0])/2,(a[1]+b[1])/2
    if abs(a[0]-b[0])<1e-9: p1=(mx-0.04,my); p2=(mx+0.04,my)
    else: p1=(mx,my-0.04); p2=(mx,my+0.04)
    s1,s2=side_kind(p1),side_kind(p2)
    if s1[0]=='ext' or s2[0]=='ext': continue
    if s1[0]=='core' or s2[0]=='core': continue
    i1,i2=s1[1],s2[1]
    u1,u2=mo[i1],mo[i2]
    if u1==u2:
        t=0.0 if tuple(sorted([i1,i2])) in openset else 0.1
    else:
        t=0.15
    a,b=overshoot(a,b)
    iw.append((a,b,t))
# core perimeter walls
cw=[]
for c in CORES:
    pts=[to_ab(p) for p in c.exterior.coords]
    for i in range(len(pts)-1): cw.append((pts[i],pts[i+1],0.15))

WALLS = merge(bw+iw+cw)

# labels
def build_labels(comps):
    labs=[]
    for r in ROOMS:
        rp=Polygon([to_xy(p) for p in r['poly']])
        best=None; ba=0
        for c in comps:
            a=rp.intersection(c).area
            if a>ba: ba=a; best=c
        if best is None:
            c=Polygon(r['poly']).representative_point(); labs.append(((c.x,c.y),r['type'],r['unit'])); continue
        c=best.representative_point()
        labs.append((to_ab((c.x,c.y)),r['type'],r['unit']))
    return labs
LABELS=[]

DOORS = [
 ((3.5,COR1),0.95,'entrance'), ((7.7,COR1),0.95,'entrance'),
 ((3.5,6.9),0.8,'room'), ((2.9,8.3),0.8,'room'), ((2.9,2.0),0.8,'room'),
 ((7.7,6.9),0.8,'room'), ((7.07,8.3),0.8,'room'), ((7.07,2.0),0.8,'room'),
 ((8.34,10.3),0.95,'room'),
 ((10.90,3.0),0.95,'entrance'), ((10.90,0.7),0.95,'entrance'), ((9.6,6.10),0.95,'room'),
 ((27.39,8.0),0.95,'entrance'),
 ((28.6,6.06),0.95,'entrance'), ((46.48,11.9),0.95,'room'), ((47.6,8.33),0.95,'entrance'),
 ((49.6,COR4),0.95,'entrance'), ((48.88,11.9),0.95,'room'),
]

if __name__=='__main__':
    walls_ab=[([a,b],t) for a,b,t in WALLS]
    _,comps0,_=simulate(walls_ab,[],DOORS)
    LABELS=build_labels(comps0)
    seen={}
    for at,typ,u in LABELS:
        k=(round(at[0],3),round(at[1],3))
        if k in seen: print('DUP LABEL (merged rooms):',u,typ,'with',seen[k])
        seen[k]=(u,typ)
    res,comps,barriers=simulate(walls_ab,LABELS,DOORS)
    print('components',len(comps),'labels',len(LABELS))
    for typ,unit,area,info in res:
        if area is None: print('BAD',typ,unit,info)
    print('--- unit nets (target) ---')
    tgt={0:32,1:66,2:55,3:51,4:51,5:55,6:32,7:49,8:66}
    for u in range(9):
        print(u, round(unit_net(res,u),2), 'tgt', tgt[u])
    print('--- rooms ---')
    for typ,unit,area,info in res:
        print(unit,typ,round(area,2) if area else area)
