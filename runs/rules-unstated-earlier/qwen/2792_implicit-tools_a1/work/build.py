from geom import *
from shapely.ops import unary_union, polygonize
from shapely.geometry import LineString, MultiLineString
import json

FAC = 0.38
DEM = 0.25     # demising / core wall real thickness
PART = 0.15    # internal partition
def g(th): return th/1.0128  # real thickness -> grid thickness (perp scale)

sL, sR = 1.011, 13.398
t_bot, t_top = 2.151, 35.541
st1b, st1t = 9.371, 11.834
st2b, st2t = 25.854, 28.321
mid1 = (st1b+st1t)/2
mid2 = (st2b+st2t)/2
sSe = 6.80
t_mid12 = 18.845

cores_g = [core_grid(c) for c in CORES]
stair1 = cores_g[1]; stair2 = cores_g[5]
shaftA = cores_g[0]; shaftB = cores_g[4]; shaftC = cores_g[2]; shaftD = cores_g[3]

walls_g = []   # (path_grid, thickness_real)
labels_g = []  # (s,t,type,unit)
doors_g = []   # (s,t,width,kind)

def W(path, th): walls_g.append((path, th))
def L(s,t,ty,u=None): labels_g.append((s,t,ty,u))
def Dr(s,t,w,k): doors_g.append((s,t,w,k))

# ---- core wrapping rings (wall hugs core outside) ----
def ring(core, th):
    r = core.buffer(g(th)/2, join_style=2)
    W(list(r.exterior.coords), th)
ring(stair1, DEM); ring(stair2, DEM)
ring(shaftA, 0.12); ring(shaftB, 0.12); ring(shaftC, 0.12); ring(shaftD, 0.12)

# ---- unit / unit demising ----
W([[sSe,mid1],[15.9,mid1]], DEM)        # U0/U1 east band + right balcony
W([[sSe,mid2],[15.9,mid2]], DEM)        # U2/U3 east band + right balcony
W([[sL,t_mid12],[sR,t_mid12]], 0.3)     # U1/U2 full width (between shafts)

# ---- balcony separating walls at main edges within bulge t-ranges ----
# left bulge1 (skip stair1 t-range); left bulge2 (skip stair2)
W([[sL,6.07],[sL,9.27]], DEM)
W([[sL,11.93],[sL,14.82]], DEM)
W([[sL,22.86],[sL,25.75]], DEM)
W([[sL,28.42],[sL,31.30]], DEM)
# right bulge1 t~6.51..14.69 ; right bulge2 t~22.99..31.17
W([[sR,6.51],[sR,14.69]], DEM)
W([[sR,22.99],[sR,31.17]], DEM)

# ================= UNIT 0 (2.5) main t[2.15,9.37] + band s[6.8,13.4] t[9.37,10.6] ====
W([[6.0,2.0],[6.0,5.7]], PART)          # bedroom | kitchen (south)
W([[0.9,5.7],[13.5,5.7]], PART)         # south | north
W([[10.0,5.7],[10.0,9.371]], PART)      # living | bath/hall
W([[10.0,8.0],[13.5,8.0]], PART)        # bath top
W([[6.7,9.371],[10.0,9.371]], PART)     # living top (east part)
W([[8.4,9.371],[8.4,10.75]], PART)      # storage | hall in band
L(3.5,3.9,'bedroom',0)
L(9.5,3.9,'kitchen',0)
L(4.0,7.5,'living',0)
L(11.7,6.8,'bathroom',0)
L(11.0,9.9,'corridor',0)
L(7.5,10.0,'storeroom',0)
Dr(4.0,9.272,1.0,'entrance')   # stair -> living
Dr(3.5,5.7,0.8,'room')         # bedroom -> living
Dr(8.0,5.7,0.8,'room')         # kitchen -> living
Dr(10.0,8.7,0.8,'room')        # living -> hall
Dr(11.7,8.0,0.8,'room')        # bath -> hall
Dr(8.4,10.0,0.8,'room')        # hall -> storage

# ================= UNIT 1 (3.5) main t[11.83,18.845] + band below t[10.6,11.83] ====
W([[2.3,11.7],[2.3,18.9]], PART)        # hall strip west
W([[6.0,11.7],[6.0,18.9]], PART)        # west | east
W([[2.3,15.3],[13.5,15.3]], PART)       # west bedrooms + east south|north (hall strip stays open)
W([[10.0,15.3],[10.0,18.9]], PART)      # kitchen | bath/storage
W([[10.0,17.0],[13.5,17.0]], PART)      # bath | storage
L(1.6,15.0,'corridor',1)
L(4.2,13.5,'bedroom',1)
L(4.2,17.0,'bedroom',1)
L(9.5,13.0,'living',1)
L(8.0,17.0,'kitchen',1)
L(11.7,16.1,'bathroom',1)
L(11.7,17.9,'storeroom',1)
Dr(1.6,11.933,1.0,'entrance')  # stair -> hall
Dr(2.3,13.5,0.8,'room')        # hall -> bedroom1
Dr(2.3,17.0,0.8,'room')        # hall -> bedroom2
Dr(6.0,13.5,0.8,'room')        # hall -> living
Dr(8.0,15.3,0.8,'room')        # living -> kitchen
Dr(10.0,16.1,0.8,'room')       # kitchen -> bath
Dr(11.7,17.0,0.8,'room')       # bath -> storage
Dr(10.0,17.9,0.8,'room')       # kitchen -> storage

# ================= UNIT 2 (3.5) main t[18.845,25.85] + band above t[25.85,27.09] ====
W([[2.3,18.7],[2.3,25.95]], PART)
W([[6.0,18.7],[6.0,25.95]], PART)
W([[2.3,22.3],[13.5,22.3]], PART)
W([[10.0,22.3],[10.0,27.2]], PART)
W([[10.0,24.0],[13.5,24.0]], PART)
L(1.6,22.0,'corridor',2)
L(4.2,20.5,'bedroom',2)
L(4.2,24.0,'bedroom',2)
L(9.5,20.5,'living',2)
L(8.0,24.0,'kitchen',2)
L(11.7,23.1,'bathroom',2)
L(11.7,25.3,'storeroom',2)
Dr(1.6,25.755,1.0,'entrance')  # stair -> hall
Dr(2.3,20.5,0.8,'room')
Dr(2.3,24.0,0.8,'room')
Dr(6.0,20.5,0.8,'room')
Dr(8.0,22.3,0.8,'room')
Dr(10.0,23.1,0.8,'room')
Dr(11.7,24.0,0.8,'room')
Dr(10.0,24.9,0.8,'room')

# ================= UNIT 3 (3.5) main t[28.32,35.54] + band below t[27.09,28.32] ====
W([[2.3,28.2],[2.3,35.6]], PART)
W([[6.0,28.2],[6.0,35.6]], PART)
W([[2.3,31.8],[13.5,31.8]], PART)
W([[10.0,31.8],[10.0,35.6]], PART)
W([[10.0,33.5],[13.5,33.5]], PART)
L(1.6,31.5,'corridor',3)
L(4.2,30.0,'bedroom',3)
L(4.2,33.5,'bedroom',3)
L(9.5,30.0,'living',3)
L(8.0,33.5,'kitchen',3)
L(11.7,32.6,'bathroom',3)
L(11.7,34.4,'storeroom',3)
Dr(1.6,28.42,1.0,'entrance')   # stair -> hall
Dr(2.3,30.0,0.8,'room')
Dr(2.3,33.5,0.8,'room')
Dr(6.0,30.0,0.8,'room')
Dr(8.0,31.8,0.8,'room')
Dr(10.0,32.6,0.8,'room')
Dr(11.7,33.5,0.8,'room')
Dr(10.0,34.4,0.8,'room')

# ---- balconies (bulges) labels ----
L(-0.2,7.7,'balcony',0)
L(14.4,8.0,'balcony',0)
L(-0.2,13.3,'balcony',1)
L(14.4,13.0,'balcony',1)
L(-0.2,24.3,'balcony',2)
L(14.4,24.3,'balcony',2)
L(-0.2,29.8,'balcony',3)
L(14.4,29.8,'balcony',3)
# balcony access doors
Dr(1.01,7.6,0.8,'room')    # U0 living -> left balcony
Dr(13.4,9.0,0.8,'room')    # U0 hall -> right balcony
Dr(1.01,13.5,0.8,'room')   # U1 hall -> left balcony
Dr(13.4,13.0,0.8,'room')   # U1 living -> right balcony
Dr(1.01,24.3,0.8,'room')   # U2 hall -> left balcony
Dr(13.4,25.0,0.8,'room')   # U2 storage -> right balcony
Dr(1.01,30.0,0.8,'room')   # U3 hall -> left balcony
Dr(13.4,30.0,0.8,'room')   # U3 living -> right balcony

# ================= transform & verify =================
def to_real():
    walls=[{'path':[list(g2r(s,t)) for s,t in p],'thickness':th} for p,th in walls_g]
    labels=[]
    for s,t,ty,u in labels_g:
        d={'at':list(g2r(s,t)),'type':ty}
        if u is not None: d['unit']=u
        labels.append(d)
    doors=[{'at':list(g2r(s,t)),'width':w,'kind':k} for s,t,w,k in doors_g]
    return {'facade':FAC,'walls':walls,'labels':labels,'doors':doors}

def verify():
    inner = outline_real.buffer(-FAC, join_style=2)
    bands=[]
    for p,th in walls_g:
        if th<=0: continue
        lr=LineString([g2r(s,t) for s,t in p])
        bands.append(lr.buffer(th/2, cap_style=2, join_style=2))
    core_real=[Polygon([g2r(s,t) for s,t in c.exterior.coords]) for c in cores_g]
    solid=unary_union(bands+core_real)
    free=inner.difference(solid)
    # split by zero-thickness walls
    zeros=[LineString([g2r(s,t) for s,t in p]) for p,th in walls_g if th==0]
    polys=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
    if zeros:
        ml=MultiLineString(zeros)
        new=[]
        for pp in polys:
            try:
                sp=split(pp, ml)
                new.extend(list(sp.geoms))
            except Exception:
                new.append(pp)
        polys=new
    # assign labels
    res={}
    unl=[]
    for pp in polys:
        if pp.area<0.05: continue
        c=pp.representative_point()
        lab=None
        for s,t,ty,u in labels_g:
            pt=Point(g2r(s,t))
            if pp.contains(pt):
                lab=(ty,u); break
        if lab is None:
            cc=pp.representative_point(); sg=r2g(cc.x,cc.y)
            unl.append((round(pp.area,2),tuple(round(v,2) for v in sg))); continue
        res.setdefault(lab,0.0)
        res[lab]+=pp.area
        cc=pp.representative_point(); sg=r2g(cc.x,cc.y)
        print('comp',lab,round(pp.area,2),'at',tuple(round(v,2) for v in sg))
    net={u:0.0 for u in range(4)}
    for (ty,u),ar in res.items():
        if ty!='balcony' and u is not None:
            net[u]+=ar
    print('--- room areas ---')
    for (ty,u),ar in sorted(res.items(), key=lambda x:(str(x[0][1]),x[0][0])):
        print(u,ty,round(ar,2))
    print('--- NET per unit (target 83) ---')
    for u in range(4): print('unit',u,round(net[u],2))
    print('unlabelled slivers', sorted(unl,reverse=True)[:15], 'count',len(unl),'sum',round(sum(a for a,_ in unl),2))
    return net

if __name__=='__main__':
    verify()
