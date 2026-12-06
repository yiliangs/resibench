import json, math
from shapely.geometry import Polygon, LineString, Point, box, MultiPolygon
from shapely.ops import polygonize, unary_union
from geom import to_st, to_xy, outline_st, cores_st, DATA

OUT = Polygon(outline_st)
CORES = [Polygon(c) for c in cores_st]
CORE_U = unary_union(CORES)
FACADE = 0.30

# core edges (st)
C0 = dict(s0=13.824, s1=16.061, t0=1.836, t1=6.981)   # stair 1
C1 = dict(s0=32.548, s1=34.834, t0=1.793, t1=6.979)   # stair 2

P = dict(
    s_RT=14.6,    # R/T boundary (s)
    t_RS=1.15,    # R/S boundary (t)
    s_TP=24.9,    # T/P boundary (s)
    s_U=30.6,     # U east end (s)
    s_PE=35.8,    # P east cap (s)
    t_PQ=-0.30,   # P/Q boundary (t)
    cor_t0=1.836, cor_t1=3.14,
)

def build(p):
    walls=[]; labels=[]; doors=[]
    def H(s0,s1,t,th): walls.append(([(s0,t),(s1,t)],th))
    def V(s,t0,t1,th): walls.append(([(s,t0),(s,t1)],th))
    def L(pt,ty,u=None): labels.append((pt,ty,u))
    def D(pt,w,kind,orient): doors.append((pt,w,kind,orient))
    sRT=p['s_RT']; tRS=p['t_RS']; sTP=p['s_TP']; sU=p['s_U']; sPE=p['s_PE']; tPQ=p['t_PQ']
    ct0=p['cor_t0']; ct1=p['cor_t1']
    NW=-5.3; SE=8.4; SW=6.0; NE=42.6   # overshoot endpoints into facade
    # ---- corridor ----
    H(16.061,32.548,ct0,0.12)          # corridor NW wall (T/P side)
    H(16.061,32.548,ct1,0.12)          # corridor SE wall (U side)
    L((24.0,(ct0+ct1)/2),'corridor')
    # ---- core walls ----
    # stair1: NW face (R), SW face (S), NE face (corridor+U), SE face (facade)
    H(C0['s0'],C0['s1'],C0['t0'],0.15)
    V(C0['s0'],C0['t0'],SE,0.15)
    V(C0['s1'],C0['t0'],SE,0.15)
    H(C0['s0'],C0['s1'],C0['t1'],0.15)
    # stair2: NW face (P), SW face (corridor+U), NE face (Q), SE face (facade)
    H(C1['s0'],C1['s1'],C1['t0'],0.15)
    V(C1['s0'],C1['t0'],SE,0.15)
    V(C1['s1'],tPQ,SE,0.15)
    H(C1['s0'],C1['s1'],C1['t1'],0.15)
    # corridor<->stair doors
    D((16.061,2.5),0.95,'room','v')    # corridor to stair1 (NE face)
    D((32.548,2.5),0.95,'room','v')    # corridor to stair2 (SW face)
    # ---- R / S boundary ----
    H(SW,C0['s0'],tRS,0.15)
    V(C0['s0'],tRS,C0['t0'],0.15)      # close S east edge below stair1
    # ---- R/T boundary ----
    V(sRT,NW,C0['t0'],0.15)
    # ---- T/P boundary ----
    V(sTP,NW,ct0,0.15)
    # ---- U east end ----
    V(sU,ct1,SE,0.15)
    # ---- P/Q boundary + P east cap ----
    H(C1['s1'],NE,tPQ,0.15)
    V(sPE,NW,tPQ,0.15)
    # jog connecting corridor NW wall (ct0) to core2 NW face (C1 t0) at s=C1.s0
    V(C1['s0'],C1['t0'],ct0,0.15)

    # ================= UNIT R (unit1, 45) =================
    # west zone s 6.44-10.3 : living (t<-0.5) + kitchen (open)
    V(10.3,NW,tRS,0.10)
    H(6.0,10.3,-0.5,0.0)               # open living/kitchen
    L((8.3,-2.6),'living',1)
    L((8.3,0.4),'kitchen',1)
    # bedroom NW east
    H(10.3,sRT,-0.9,0.10)
    L((12.4,-2.2),'bedroom',1)
    # bath
    H(10.3,12.4,0.75,0.10)
    V(12.4,-0.9,0.75,0.10)
    L((11.3,-0.1),'bathroom',1)
    # hall = rest (label in east part)
    L((13.5,0.6),'corridor',1)
    D((14.2,C0['t0']),0.95,'entrance','h')   # R entrance from stair1 NW face
    D((10.3,0.95),0.8,'room','v')            # hall->kitchen
    D((13.5,-0.9),0.8,'room','h')            # hall->bedroom
    D((11.3,0.75),0.8,'room','h')            # hall->bath

    # ================= UNIT S (unit5, 44) =================
    V(10.4,tRS,SE,0.10)
    H(6.0,10.4,4.7,0.10)
    L((8.4,2.9),'living',5)
    L((8.4,6.3),'bedroom',5)
    H(10.4,13.824,4.7,0.10)
    L((12.1,5.9),'kitchen',5)
    H(10.4,12.3,3.1,0.10)
    V(12.3,tRS,3.1,0.10)
    L((11.3,2.1),'bathroom',5)
    L((13.1,3.9),'corridor',5)
    D((C0['s0'],3.8),0.95,'entrance','v')    # S entrance from stair1 SW face
    D((10.4,3.9),0.8,'room','v')             # hall->living
    D((8.4,4.7),0.8,'room','h')              # living->bedroom
    D((11.5,4.7),0.8,'room','h')             # hall->kitchen
    D((11.3,3.1),0.8,'room','h')             # hall->bath

    # ================= UNIT T (unit2, 53) =================
    H(sRT,sTP,0.3,0.10)
    V(19.3,NW,0.3,0.10)                      # bedroom / kitchen
    V(21.75,NW,0.3,0.10)                     # kitchen / living
    L((17.4,-1.2),'bedroom',2)
    L((20.5,-1.2),'kitchen',2)
    L((23.7,-2.4),'living',2)
    # SE strip: hall sRT-21.0, bath 21.0-23.0, storeroom 23.0-sTP
    V(21.0,0.3,ct0,0.10)
    V(23.0,0.3,ct0,0.10)
    L((18.0,1.1),'corridor',2)
    L((22.0,1.1),'bathroom',2)
    L((24.3,1.1),'storeroom',2)
    D((17.0,ct0),0.95,'entrance','h')        # T entrance from corridor
    D((17.5,0.3),0.8,'room','h')             # hall->bedroom
    D((20.0,0.3),0.8,'room','h')             # hall->kitchen
    D((21.0,1.1),0.8,'room','v')             # hall->bath
    D((21.75,-1.0),0.8,'room','v')           # kitchen->living
    D((24.0,0.3),0.8,'room','h')             # living->storeroom

    # ================= UNIT U (unit0, 54) =================
    V(18.2,ct1,SE,0.10)
    H(16.061,18.2,5.0,0.10)
    L((17.1,4.1),'corridor',0)
    L((17.1,6.0),'bathroom',0)
    V(20.8,ct1,SE,0.0)                       # open kitchen/living
    L((19.5,5.0),'kitchen',0)
    L((23.1,5.0),'living',0)
    V(25.4,ct1,SE,0.10)
    L((27.3,5.0),'bedroom',0)
    V(29.2,ct1,SE,0.10)
    L((29.9,5.0),'storeroom',0)
    D((17.0,ct1),0.95,'entrance','h')        # U entrance from corridor
    D((18.2,4.0),0.8,'room','v')             # hall->kitchen
    D((17.0,5.0),0.8,'room','h')             # hall->bath
    D((25.4,5.0),0.8,'room','v')             # living->bedroom
    D((29.2,5.0),0.8,'room','v')             # bedroom->storeroom

    # ================= UNIT P (unit3, 54) =================
    H(sTP,C1['s1'],0.2,0.10)
    V(27.74,NW,0.2,0.10)                     # kitchen / bedroom
    V(32.5,NW,0.2,0.10)                      # bedroom / living
    L((26.7,-2.4),'kitchen',3)
    L((30.0,-1.3),'bedroom',3)
    L((36.0,-2.6),'living',3)
    # SE strip: hall sTP-30.0, bath 30.0-32.0, storeroom 32.0-C1.s1
    V(30.0,0.2,ct0,0.10)
    V(32.0,0.2,C1['t0'],0.10)
    L((28.0,1.0),'corridor',3)
    L((31.0,1.0),'bathroom',3)
    L((33.4,1.0),'storeroom',3)
    D((28.0,ct0),0.95,'entrance','h')        # P entrance from corridor
    D((26.7,0.2),0.8,'room','h')             # hall->kitchen
    D((29.5,0.2),0.8,'room','h')             # hall->bedroom
    D((30.0,1.0),0.8,'room','v')             # hall->bath
    D((32.5,-1.0),0.8,'room','v')            # bedroom->living
    D((33.5,0.2),0.8,'room','h')             # living->storeroom

    # ================= UNIT Q (unit4, 53) =================
    V(38.0,tPQ,SE,0.10)
    H(38.0,NE,3.6,0.10)
    L((40.0,5.7),'living',4)
    L((40.0,1.6),'bedroom',4)
    H(C1['s1'],38.0,3.6,0.10)
    L((36.4,5.3),'kitchen',4)
    H(C1['s1'],36.8,1.8,0.10)
    V(36.8,tPQ,1.8,0.10)
    L((35.8,0.7),'bathroom',4)
    L((37.4,2.7),'corridor',4)
    D((C1['s1'],2.7),0.95,'entrance','v')    # Q entrance from stair2 NE face
    D((35.8,3.6),0.8,'room','h')             # hall->kitchen
    D((35.8,1.8),0.8,'room','h')             # hall->bath
    D((38.0,1.5),0.8,'room','v')             # hall->bedroom
    D((40.0,3.6),0.8,'room','h')             # bedroom->living
    D((38.0,5.0),0.8,'room','v')             # kitchen->living
    return walls,labels,doors

def simulate(walls,labels,doors,facade=FACADE):
    interior = OUT.buffer(-facade, join_style=2)
    bands=[]
    for path,th in walls:
        w = max(th,0.001)/2.0
        ls=LineString(path)
        bands.append(ls.buffer(w,cap_style=2,join_style=2))
    band=unary_union(bands).intersection(OUT)
    free=interior.difference(band).difference(CORE_U)
    polys=[]
    def collect(g):
        if g.geom_type=='Polygon': polys.append(g)
        elif g.geom_type=='MultiPolygon':
            for gg in g.geoms: polys.append(gg)
    collect(free)
    # assign labels
    rooms=[]
    for pt,ty,u in labels:
        hit=None
        for poly in polys:
            if poly.contains(Point(pt)):
                hit=poly;break
        rooms.append((ty,u,hit.area if hit else None,hit))
    # unlabeled
    lab_polys=[r[3] for r in rooms if r[3]]
    un=[]
    for poly in polys:
        if not any(poly.equals(lp) for lp in lab_polys):
            un.append((poly.area,poly.centroid.coords[0]))
    return rooms,un,polys

def report(p):
    walls,labels,doors=build(p)
    rooms,un,polys=simulate(walls,labels,doors)
    targets={0:54,1:45,2:53,3:54,4:53,5:44}
    sums={u:0.0 for u in targets}
    print("ROOMS:")
    for ty,u,a,poly in rooms:
        print(f"  unit{u} {ty:10s} {a if a else 'MISSING':>8}")
        if a and u is not None: sums[u]+=a
    print("UNIT NET vs TARGET:")
    for u in sorted(targets):
        print(f"  unit{u}: {sums[u]:6.2f}  target {targets[u]}  diff {sums[u]-targets[u]:+.2f}")
    print("UNLABELED:")
    for a,c in sorted(un,reverse=True):
        if a>0.05: print(f"  {a:6.2f}  at s={c[0]:.2f} t={c[1]:.2f}")
    print("total labeled", round(sum(sums.values()),2))
    return rooms,un

def debug(p):
    import os
    if os.path.exists('/home/agent/work/params.json'):
        p=json.load(open('/home/agent/work/params.json'))
    walls,labels,doors=build(p)
    rooms,un,polys=simulate(walls,labels,doors)
    from shapely.geometry import Point
    print("POLYGONS (area, bounds, labels):")
    for poly in sorted(polys,key=lambda q:-q.area):
        if poly.area<0.05: continue
        ls=[f"{ty}/u{u}" for pt,ty,u in labels if poly.contains(Point(pt))]
        b=poly.bounds
        print(f"  {poly.area:7.2f} s[{b[0]:.2f},{b[2]:.2f}] t[{b[1]:.2f},{b[3]:.2f}]  {ls}")

TARGETS={0:54,1:45,2:53,3:54,4:53,5:44}
def nets(p):
    walls,labels,doors=build(p)
    rooms,un,polys=simulate(walls,labels,doors)
    sums={u:0.0 for u in TARGETS}
    ok=True
    for ty,u,a,poly in rooms:
        if a is None: ok=False
        if u is not None and a: sums[u]+=a
    unused=sum(a for a,c in un if a>0.05)
    return sums,ok,unused

def score(p):
    sums,ok,unused=nets(p)
    if not ok: return 1e9,None
    err=sum((sums[u]-TARGETS[u])**2 for u in TARGETS)
    return err+0.02*unused, sums

def tune(p):
    bounds=dict(s_RT=(13.9,16.0),t_RS=(0.6,1.8),s_TP=(23.5,26.0),
                s_U=(30.2,32.4),s_PE=(35.7,41.5),t_PQ=(-1.5,0.4))
    best=p.copy(); bs,_=score(best)
    steps=dict(s_RT=0.4,t_RS=0.2,s_TP=0.4,s_U=0.4,s_PE=0.6,t_PQ=0.2)
    for it in range(60):
        improved=False
        for k in bounds:
            for d in (+steps[k],-steps[k]):
                cand=best.copy(); cand[k]=round(best[k]+d,3)
                lo,hi=bounds[k]
                if not(lo<=cand[k]<=hi): continue
                sc,_=score(cand)
                if sc<bs-1e-6:
                    best,bs=cand,sc; improved=True
        if not improved:
            for k in steps: steps[k]*=0.5
            if max(steps.values())<0.01: break
    return best,bs

if __name__=='__main__':
    import sys
    if 'debug' in sys.argv: debug(P)
    elif 'tune' in sys.argv:
        b,bs=tune(P)
        print('params',b); print('score',round(bs,3))
        sums,ok,unused=nets(b)
        for u in sorted(TARGETS): print(f"unit{u}: {sums[u]:.2f} target {TARGETS[u]} diff {sums[u]-TARGETS[u]:+.2f}")
        print('unused',round(unused,2))
        json.dump(b,open('/home/agent/work/params.json','w'))
    else: report(P)
