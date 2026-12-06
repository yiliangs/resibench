import json, math, itertools, sys
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from geom import PLATE, COREPOLY, CORE_UV, to_xy

FAC = 0.30
T_DEM, T_PUB, T_CORE, T_INT = 0.20, 0.15, 0.20, 0.10

# fixed uv geometry
cl_bot, cl_top = 6.40, 7.70
h_bot = 6.40
core_l, core_r, core_b = 10.34, 12.92, 8.25
lk_r = 14.20
top, botL, botR, left, right = 10.48, 0.03, -1.56, 0.0, 21.88

def make(a=5.49, dem=12.92, g_end=19.00, cl_top=7.70, cl_bot=6.40):
    walls=[]
    h_bot=cl_bot
    def W(p,t): walls.append((p,t))
    # public
    W([(a,cl_bot),(core_l,cl_bot)],T_PUB)
    W([(a,cl_top),(core_l,cl_top)],T_PUB)
    W([(a,cl_bot),(a,cl_top)],T_PUB)
    W([(core_l,h_bot),(lk_r,h_bot)],T_PUB)
    W([(lk_r,h_bot),(lk_r,core_b)],T_PUB)
    W([(core_l,cl_top),(core_l,core_b)],T_PUB)
    W([(lk_r,core_b),(g_end,core_b)],T_PUB)
    W([(g_end,core_b),(g_end,top)],T_PUB)
    W([(core_l,cl_bot),(core_l,cl_top)],0.0)   # CL / H (open public junctions)
    W([(core_r,h_bot),(core_r,core_b)],0.0)    # H / LK
    W([(core_r,core_b),(lk_r,core_b)],0.0)     # LK / G
    W(CORE_UV+[CORE_UV[0]],T_CORE)
    # demising
    W([(dem,-1.30),(dem,h_bot)],T_DEM)
    # unit0 : zone A + top strip = living/dining/kitchen ; bottom = 3 beds + bath + store + hall
    b1=a+2.67; b2=a+5.33; e1=a+2.0; e2=a+4.3
    W([(left,5.30),(a,5.30)],T_INT)            # living / dining (zone A)
    W([(left,cl_top),(3.30,cl_top)],T_INT)     # dining / kitchen
    W([(3.30,cl_top),(3.30,top)],T_INT)        # kitchen / upper dining
    W([(a,cl_top),(a,top)],0.0)                # open-plan dining / top-strip living
    W([(a,botL),(a,cl_bot)],T_INT)             # zone A / bottom rooms
    W([(a,4.80),(dem,4.80)],T_INT)             # hall+bath+store / corridor C0
    W([(e1,4.80),(e1,cl_bot)],T_INT)           # entry hall / bath
    W([(e2,4.80),(e2,cl_bot)],T_INT)           # bath / storage
    W([(a,3.60),(dem,3.60)],T_INT)             # corridor C0 / bedrooms
    W([(b1,botR),(b1,3.60)],T_INT)             # bed1 / bed2
    W([(b2,botR),(b2,3.60)],T_INT)             # bed2 / bed3
    # unit1
    W([(18.30,botR),(18.30,core_b)],T_INT)
    W([(dem,3.40),(18.30,3.40)],T_INT)
    W([(15.80,botR),(15.80,3.40)],T_INT)
    W([(lk_r,4.40),(18.30,4.40)],T_INT)
    W([(lk_r,4.40),(lk_r,6.40)],T_INT)
    W([(16.40,4.40),(16.40,6.40)],T_INT)
    W([(lk_r,6.40),(18.30,6.40)],T_INT)
    W([(18.30,4.40),(right,4.40)],0.0)        # open kitchen niche in living
    W([(18.30,6.40),(right,6.40)],0.0)
    labels=[
     ((8.0,7.05),'corridor',None),((11.6,7.3),'corridor',None),
     ((13.5,7.3),'corridor',None),((16.5,9.3),'corridor',None),
     ((a/2,2.6),'living',0),((a/2,6.5),'dining',0),((1.6,9.0),'kitchen',0),
     (((a+core_l)/2,9.0),'dining',0),
     ((a+1.0,5.6),'corridor',0),((a+3.15,5.6),'bathroom',0),
     (((e2+dem)/2,5.6),'storeroom',0),((a+4.0,4.2),'corridor',0),
     ((a+1.3,1.0),'bedroom',0),((a+4.0,1.0),'bedroom',0),(((b2+dem)/2,1.0),'bedroom',0),
     ((20.0,1.5),'living',1),((20.0,5.4),'kitchen',1),((20.0,7.3),'dining',1),
     ((14.3,0.9),'bedroom',1),((17.0,0.9),'bedroom',1),
     ((15.3,5.4),'storeroom',1),((17.3,5.4),'bathroom',1),
     ((13.5,5.4),'corridor',1),((16.0,7.3),'corridor',1),
    ]
    doors=[
     ((a+1.0,cl_bot),0.95,'entrance',(1,0)),((13.5,h_bot),0.95,'entrance',(1,0)),
     # unit0
     ((a,5.0),0.85,'room',(0,1)),          # living -> entry hall
     ((a,5.6),0.85,'room',(0,1)),          # dining -> entry hall
     ((a+1.0,4.80),0.85,'room',(1,0)),     # entry hall -> C0
     ((a+1.3,3.60),0.85,'room',(1,0)),     # C0 -> bed1
     ((a+4.0,3.60),0.85,'room',(1,0)),     # C0 -> bed2
     (((b2+dem)/2,3.60),0.85,'room',(1,0)), # C0 -> bed3
     ((a+3.15,4.80),0.80,'room',(1,0)),    # C0 -> bath
     (((e2+dem)/2,4.80),0.80,'room',(1,0)),# C0 -> storage
     ((1.6,cl_top),0.85,'room',(1,0)),     # dining -> kitchen
     ((3.30,9.0),0.85,'room',(0,1)),       # kitchen -> upper dining
     # unit1
     ((17.3,6.40),0.80,'room',(1,0)),((15.0,6.40),0.85,'room',(1,0)),
     ((18.30,7.3),0.85,'room',(0,1)),((lk_r,5.4),0.85,'room',(0,1)),
     ((14.3,3.40),0.85,'room',(1,0)),((17.0,3.40),0.85,'room',(1,0)),
     ((17.3,4.40),0.80,'room',(1,0)),((18.30,3.9),0.85,'room',(0,1)),
    ]
    return walls,labels,doors

def evaluate(a=5.49, dem=12.92, g_end=19.00, cl_top=7.70, verbose=False):
    walls,labels,doors=make(a,dem,g_end,cl_top)
    facade=PLATE.difference(PLATE.buffer(-FAC,join_style=2))
    solids=[facade,COREPOLY]
    for p,t in walls:
        if t>0: solids.append(LineString(p).buffer(t/2,cap_style=1,join_style=2))
    solid=unary_union(solids)
    free=PLATE.difference(solid)
    cs=[free] if free.geom_type=='Polygon' else list(free.geoms)
    def lab(c):
        for at,typ,un in labels:
            if c.contains(Point(at)): return (typ,un)
        return None
    ua={0:0.,1:0.}; pub=0.; unl=[]
    for c in cs:
        L=lab(c)
        if L is None: unl.append(c.area); continue
        if L[1] is None: pub+=c.area
        else: ua[L[1]]+=c.area
    cov=(PLATE.area-sum(unl))/PLATE.area*100
    # connectivity
    ids={id(c):i for i,c in enumerate(cs)}
    def drect(at,w,dr):
        dr=np.array(dr,float); dr/=np.linalg.norm(dr); n=np.array([-dr[1],dr[0]]); p=np.array(at); L=0.5
        return Polygon([p+dr*w/2+n*L/2,p+dr*w/2-n*L/2,p-dr*w/2-n*L/2,p-dr*w/2+n*L/2])
    adj={i:set() for i in range(len(cs))}; bad_door=0
    for at,w,k,dr in doors:
        r=drect(at,w,dr); touch=[c for c in cs if c.intersects(r)]
        if len(touch)<2: bad_door+=1
        for x,y in itertools.combinations(touch,2):
            adj[ids[id(x)]].add(ids[id(y)]); adj[ids[id(y)]].add(ids[id(x)])
    ok=True
    for un in (0,1):
        rids=[ids[id(c)] for c in cs if lab(c) and lab(c)[1]==un]
        seen=set(); st=[rids[0]] if rids else []
        while st:
            x=st.pop()
            if x in seen: continue
            seen.add(x)
            for y in adj[x]:
                if y in rids: st.append(y)
        if any(i not in seen for i in rids): ok=False
        if not any(lab(cs[j]) and lab(cs[j])[1] is None for i in rids for j in adj[i]): ok=False
    if verbose:
        print('unit0',round(ua[0],2),'unit1',round(ua[1],2),'public',round(pub,2),'cov',round(cov,2),'unl',round(sum(unl),2),'conn',ok,'baddoor',bad_door)
        for c in sorted(cs,key=lambda x:-x.area):
            print('  ',round(c.area,2),lab(c),[round(v,2) for v in c.centroid.coords[0]])
    return ua[0],ua[1],pub,cov,ok,bad_door,sum(unl)

if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='search':
        res=[]
        for a in [4.8,5.0,5.2,5.4]:
            for dem in [11.9,12.0,12.1,12.2,12.3,12.4]:
                for g in [21.88]:
                    for ct in [7.70,7.85,8.00,8.15]:
                        u0,u1,pub,cov,ok,bd,unl=evaluate(a,dem,g,ct)
                        if not ok or bd>0 or unl>0.5 or cov<95: continue
                        err=abs(u0-103)+abs(u1-80)
                        res.append((round(err,3),a,dem,g,ct,round(u0,2),round(u1,2),round(pub,2)))
        res.sort()
        for r in res[:10]: print(r)
    else:
        evaluate(verbose=True)
