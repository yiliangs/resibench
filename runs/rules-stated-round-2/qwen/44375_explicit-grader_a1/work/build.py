import json, math
import numpy as np
from shapely.geometry import Polygon, MultiPolygon, LineString, Point, box
from shapely.ops import unary_union, split
import geo

FAC = 0.30
OUT = geo.OUTLINE_L
INNER = OUT.buffer(-FAC)
CORES = unary_union([g for t, g in geo.CORES_L])

ROOMS = []
def R(x0,y0,x1,y1,t,u):
    ROOMS.append(dict(rect=(x0,y0,x1,y1), type=t, unit=u, id=len(ROOMS)))
    return ROOMS[-1]['id']
OPEN = []
DOORS = []
def D(x,y,w,kind,o):
    DOORS.append(dict(at=(x,y),width=w,kind=kind,orient=o))

# ============================ ROOMS (local coords) ============================
LL=-0.30; LR=14.50; LB=-0.30
UL=-3.85; UR=10.90; UT=43.50
# UNIT 0 bottom
a=R(LL,LB,5.60,4.30,'living',0)
e=R(5.60,LB,9.30,4.30,'bedroom',0)      # bedC
c=R(9.30,LB,LR,4.30,'bedroom',0)        # bedA first
d=R(LL,4.30,3.30,8.12,'bedroom',0)      # bedB
b=R(3.30,4.30,5.50,8.12,'kitchen',0)    # open to living
g=R(5.50,4.30,7.50,6.70,'bathroom',0)   # bath1
h=R(5.50,6.70,7.50,8.12,'bathroom',0)   # bath2
f=R(7.50,4.30,9.60,8.12,'corridor',0)   # hall vertical
i=R(9.60,4.30,11.00,6.92,'storeroom',0)
f2=R(9.60,6.92,13.95,8.12,'corridor',0) # entry to stair
OPEN += [(a,b)]
# UNIT 1 zone B lower
a=R(LL,8.12,6.30,12.22,'living',1)
b=R(6.30,8.12,9.30,12.22,'kitchen',1)
e=R(9.30,8.12,11.68,12.22,'corridor',1)  # hall at stair
c=R(LL,12.22,8.30,13.80,'bedroom',1)
d=R(LL,13.80,8.30,15.90,'bedroom',1)
f=R(8.30,12.22,10.00,15.90,'bathroom',1)
g=R(10.00,12.22,11.68,15.90,'storeroom',1)
OPEN += [(a,b)]
# UNIT 3 zone B upper
a=R(LL,15.90,6.30,20.00,'living',3)
b=R(6.30,15.90,9.30,20.00,'kitchen',3)
e=R(9.30,15.90,11.68,20.00,'corridor',3)
c=R(LL,20.00,8.30,21.58,'bedroom',3)
d=R(LL,21.58,8.30,23.78,'bedroom',3)
f=R(8.30,20.00,10.00,23.78,'bathroom',3)
g=R(10.00,20.00,11.68,23.78,'storeroom',3)
OPEN += [(a,b)]
# UNIT 4 upper-left + wing
a=R(UL,23.78,2.00,26.75,'bedroom',4)
b=R(UL,26.75,2.00,30.20,'living',4)
c=R(UL,30.20,1.60,32.56,'bedroom',4)
d=R(UL,32.56,1.60,35.04,'bedroom',4)
e=R(2.00,27.22,4.10,30.20,'kitchen',4)
f=R(4.10,27.22,5.90,30.20,'bathroom',4)
g=R(5.90,27.22,9.40,30.20,'bathroom',4)
h=R(1.60,30.20,9.40,31.40,'corridor',4)
i=R(1.60,31.40,2.50,35.04,'corridor',4)
j=R(3.00,31.40,4.60,35.04,'storeroom',4)
k=R(4.60,31.40,7.00,35.04,'bathroom',4)
OPEN += [(b,e)]
# UNIT 2 top
a=R(UL,35.04,3.00,39.14,'living',2)
b=R(3.00,36.20,6.00,39.14,'kitchen',2)
c=R(6.00,36.20,UR,39.14,'bedroom',2)
d=R(UL,39.14,1.25,UT,'bedroom',2)
e=R(1.25,39.14,5.25,UT,'bedroom',2)
f=R(5.25,39.14,UR,40.90,'corridor',2)
g=R(5.25,40.90,8.00,UT,'bathroom',2)
h=R(8.00,40.90,UR,UT,'bathroom',2)
j=R(3.00,35.04,10.31,36.20,'corridor',2)
OPEN += [(a,b)]

# entrances
D(12.80,8.12,1.0,'entrance','h')   # unit0 -> stair (into f2)
D(11.78,10.0,1.0,'entrance','v')   # unit1 -> stair (into hall e)
D(11.78,17.5,1.0,'entrance','v')   # unit3 -> stair (into hall e)
D(9.30,30.60,1.0,'entrance','v')   # unit4 -> stair (into corridor h)
D(9.30,35.19,1.0,'entrance','h')   # unit2 -> stair (into corridor j)
# internal doors
# unit0
D(5.60,2.00,0.9,'room','v')   # living a <-> bedC e
D(8.00,4.30,0.9,'room','h')   # bedC e <-> hall f
D(9.45,4.30,0.9,'room','h')   # bedA c <-> hall f
D(1.50,4.30,0.9,'room','h')   # bedB d <-> living a
D(7.50,5.00,0.8,'room','v')   # bath1 g <-> hall f
D(7.50,7.30,0.8,'room','v')   # bath2 h <-> hall f
D(10.50,6.92,0.8,'room','h')  # storage i <-> entry f2
D(9.60,7.50,0.9,'room','v')   # hall f <-> entry f2
# unit1
D(9.30,10.0,0.9,'room','v')   # kitchen b <-> hall e
D(2.00,12.22,0.9,'room','h')  # bedA c <-> living a
D(2.00,13.80,0.9,'room','h')  # bedB d <-> bedA c
D(9.80,12.22,0.8,'room','h')  # bath f <-> hall e
D(10.80,12.22,0.8,'room','h') # store g <-> hall e
# unit3
D(9.30,18.0,0.9,'room','v')
D(2.00,20.00,0.9,'room','h')
D(2.00,21.58,0.9,'room','h')
D(9.80,20.00,0.8,'room','h')
D(10.80,20.00,0.8,'room','h')
# unit4
D(1.00,26.75,0.9,'room','h')  # bedA a <-> living b
D(1.00,30.20,0.9,'room','h')  # bedB c <-> living b
D(1.60,33.50,0.9,'room','v')  # bedC d <-> corridor i
D(2.00,30.20,0.9,'room','h')  # living b <-> corridor h
D(5.00,30.20,0.8,'room','h')  # bath1 f <-> corridor h
D(8.00,30.20,0.8,'room','h')  # bath2 g <-> corridor h
D(3.80,31.40,0.8,'room','h')  # storage j <-> corridor h
D(5.50,31.40,0.8,'room','h')  # bath3 k <-> corridor h
D(2.00,31.40,0.9,'room','h')  # corridor i <-> corridor h
# unit2
D(3.00,35.60,0.9,'room','v')  # corridor j <-> living a
D(5.50,39.14,0.9,'room','h')  # kitchen b <-> corridor f
D(4.50,36.20,0.9,'room','h')  # corridor j <-> kitchen b
D(8.00,36.20,0.9,'room','h')  # corridor j <-> bedA c
D(8.00,39.14,0.9,'room','h')  # bedA c <-> corridor f
D(0.00,39.14,0.9,'room','h')  # bedB d <-> living a
D(5.25,40.00,0.9,'room','v')  # bedC e <-> corridor f
D(6.50,40.90,0.8,'room','h')  # bath1 g <-> corridor f
D(9.00,40.90,0.8,'room','h')  # bath2 h <-> corridor f

# ============================ WALL GENERATOR ============================
def gen_walls():
    xs=sorted({r['rect'][0] for r in ROOMS}|{r['rect'][2] for r in ROOMS})
    ys=sorted({r['rect'][1] for r in ROOMS}|{r['rect'][3] for r in ROOMS})
    openset={frozenset(o) for o in OPEN}
    segs=[]  # (p0,p1,thickness,kind)
    def neighbor(p):
        for r in ROOMS:
            x0,y0,x1,y1=r['rect']
            if x0<p[0]<x1 and y0<p[1]<y1:
                return ('room',r)
        if CORES.contains(Point(p)): return ('core',None)
        if not OUT.contains(Point(p)): return ('outside',None)
        if not INNER.contains(Point(p)): return ('facade',None)
        return ('unused',None)
    for r in ROOMS:
        x0,y0,x1,y1=r['rect']
        edges=[((x0,y0),(x1,y0),(0,-1)),((x0,y1),(x1,y1),(0,1)),
               ((x0,y0),(x0,y1),(-1,0)),((x1,y0),(x1,y1),(1,0))]
        for (p0,p1,n) in edges:
            horiz = p0[1]==p1[1]
            if horiz:
                cuts=[x for x in xs if p0[0]<x<p1[0]]
                pts=[p0[0]]+cuts+[p1[0]]
                subs=[((pts[k],p0[1]),(pts[k+1],p0[1])) for k in range(len(pts)-1)]
            else:
                cuts=[y for y in ys if p0[1]<y<p1[1]]
                pts=[p0[1]]+cuts+[p1[1]]
                subs=[((p0[0],pts[k]),(p0[0],pts[k+1])) for k in range(len(pts)-1)]
            for s0,s1 in subs:
                if abs(s0[0]-s1[0])+abs(s0[1]-s1[1])<1e-6: continue
                m=((s0[0]+s1[0])/2,(s0[1]+s1[1])/2)
                p=(m[0]+n[0]*0.02,m[1]+n[1]*0.02)
                nb,rr=neighbor(p)
                if nb in ('facade','outside'): continue
                if nb=='room':
                    if rr['id']==r['id']: continue
                    same = rr['unit']==r['unit'] and r['unit'] is not None
                    if same:
                        t=0.0 if frozenset((r['id'],rr['id'])) in openset else 0.20
                    else:
                        t=0.30
                    if r['id']>rr['id']: continue  # dedup
                    segs.append((s0,s1,t,'room'))
                elif nb=='core':
                    t=0.30
                    o0=(s0[0]-n[0]*t/2,s0[1]-n[1]*t/2)
                    o1=(s1[0]-n[0]*t/2,s1[1]-n[1]*t/2)
                    segs.append((o0,o1,t,'core'))
                else: # unused
                    segs.append((s0,s1,0.30,'perim'))
    return segs

def merge_segs(segs):
    # merge collinear contiguous same thickness
    out=[]
    used=[False]*len(segs)
    for i,(s0,s1,t,k) in enumerate(segs):
        if used[i]: continue
        horiz=abs(s0[1]-s1[1])<1e-9
        line=[s0,s1]; used[i]=True
        changed=True
        while changed:
            changed=False
            for j,(a0,a1,t2,k2) in enumerate(segs):
                if used[j] or abs(t2-t)>1e-9: continue
                h2=abs(a0[1]-a1[1])<1e-9
                if h2!=horiz: continue
                if horiz and abs(a0[1]-s0[1])>1e-9: continue
                if not horiz and abs(a0[0]-s0[0])>1e-9: continue
                lo,hi=min(line),max(line)
                amin,amax=min(a0,a1),max(a0,a1)
                if amin[0 if horiz else 1]<=hi[0 if horiz else 1]+1e-6 and amax[0 if horiz else 1]>=lo[0 if horiz else 1]-1e-6:
                    line=[min(lo,amin),max(hi,amax)]; used[j]=True; changed=True
        out.append((line[0],line[1],t,k))
    return out

# ============================ CONVERTER ============================
def wall_poly(segs):
    polys=[]
    for s0,s1,t,k in segs:
        if t<=0: continue
        ls=LineString([s0,s1])
        polys.append(ls.buffer(t/2,cap_style=2))
    return unary_union(polys)

def convert(segs):
    solid=unary_union([OUT.difference(INNER),CORES,wall_poly(segs)])
    free=OUT.difference(solid)
    zero=[LineString([s0,s1]) for s0,s1,t,k in segs if t<=0]
    polys=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
    for ln in zero:
        new=[]
        for p in polys:
            if p.intersects(ln):
                try:
                    parts=split(p,ln)
                    new+=list(parts.geoms)
                except Exception:
                    new.append(p)
            else:
                new.append(p)
        polys=new
    polys=[p for p in polys if p.area>0.05]
    # match labels (room centers)
    labels=[]
    for r in ROOMS:
        x0,y0,x1,y1=r['rect']
        cx,cy=(x0+x1)/2,(y0+y1)/2
        best=None
        for p in polys:
            if p.contains(Point(cx,cy)):
                best=p;break
        labels.append((r,best))
    return polys,labels,solid

def report():
    segs=merge_segs(gen_walls())
    polys,labels,solid=convert(segs)
    print('=== ROOM AREAS ===')
    nets={}
    for r,p in labels:
        ar=p.area if p else 0
        u=r['unit']
        if u is not None: nets[u]=nets.get(u,0)+ar
        x0,y0,x1,y1=r['rect']
        flag='' if p else '  <<< NO SPACE'
        print(f"u{u} {r['type']:9s} rect={r['rect']} area={ar:6.2f}{flag}")
    print('=== NET PER UNIT ===')
    tgt={0:87,1:75,2:93,3:75,4:86}
    for u in sorted(nets):
        print(f"unit {u}: net={nets[u]:.2f} target={tgt[u]} range[{tgt[u]*0.9:.1f},{tgt[u]*1.1:.1f}] {'OK' if tgt[u]*0.9<=nets[u]<=tgt[u]*1.1 else 'BAD'}")
    labeled=unary_union([p for r,p in labels if p])
    unused=OUT.area-solid.area-labeled.area
    print('=== TILING ===')
    print('plate',round(OUT.area,2),'solid',round(solid.area,2),'labeled',round(labeled.area,2),'unused',round(unused,2),'pct',round(100*(1-unused/OUT.area),2))
    return segs,polys,labels

def write_layout(segs):
    walls=[]
    for s0,s1,t,k in segs:
        w=geo.to_world_pts([s0,s1])
        walls.append({'path':[[round(float(x),2),round(float(y),2)] for x,y in w],'thickness':round(t,2)})
    labels=[]
    for r in ROOMS:
        x0,y0,x1,y1=r['rect']
        c=geo.to_world_pts([[(x0+x1)/2,(y0+y1)/2]])[0]
        d={'at':[round(float(c[0]),2),round(float(c[1]),2)],'type':r['type']}
        if r['unit'] is not None: d['unit']=r['unit']
        labels.append(d)
    doors=[]
    for dd in DOORS:
        c=geo.to_world_pts([dd['at']])[0]
        doors.append({'at':[round(float(c[0]),2),round(float(c[1]),2)],'width':dd['width'],'kind':dd['kind']})
    obj={'facade':FAC,'walls':walls,'labels':labels,'doors':doors}
    json.dump(obj,open('/home/agent/work/layout.json','w'))
    print('wrote layout.json:',len(walls),'walls',len(labels),'labels',len(doors),'doors')

def connect_report():
    segs=merge_segs(gen_walls())
    polys,labels,solid=convert(segs)
    # map component id -> label
    comp_of={}
    for idx,(r,p) in enumerate(labels):
        comp_of[idx]=p
    def comp_at(pt):
        for idx,(r,p) in enumerate(labels):
            if p and p.contains(Point(pt)):
                return idx
        return None
    import collections
    adj=collections.defaultdict(set)
    for dd in DOORS:
        x,y=dd['at']; o=dd['orient']; w=dd['width']
        if o=='h':
            p1=(x,y-0.18); p2=(x,y+0.18)
        else:
            p1=(x-0.18,y); p2=(x+0.18,y)
        c1=comp_at(p1); c2=comp_at(p2)
        if c1 is not None and c2 is not None and c1!=c2:
            adj[c1].add(c2); adj[c2].add(c1)
        else:
            print('  DOOR BAD',dd['at'],'sides',c1,c2)
    for a,b in OPEN:
        adj[a].add(b); adj[b].add(a)
    # entrance room per unit
    print('=== CONNECTIVITY ===')
    for u in [0,1,2,3,4]:
        ids=[idx for idx,(r,p) in enumerate(labels) if r['unit']==u]
        # find entrance
        ent=None
        for dd in DOORS:
            if dd['kind']!='entrance': continue
            x,y=dd['at']; o=dd['orient']
            p1=(x,y-0.45) if o=='h' else (x-0.45,y)
            p2=(x,y+0.45) if o=='h' else (x+0.45,y)
            for pt in (p1,p2):
                c=comp_at(pt)
                if c is not None and labels[c][0]['unit']==u:
                    ent=c
        if ent is None:
            print('unit',u,'NO ENTRANCE FOUND'); continue
        seen={ent}; stack=[ent]
        while stack:
            c=stack.pop()
            for n in adj[c]:
                if n not in seen and n in ids:
                    seen.add(n); stack.append(n)
        missing=[labels[i][0]['type'] for i in ids if i not in seen]
        print('unit',u,'entrance room',labels[ent][0]['type'],'unreached',missing)

if __name__=='__main__':
    segs,polys,labels=report()
    connect_report()
    write_layout(segs)
