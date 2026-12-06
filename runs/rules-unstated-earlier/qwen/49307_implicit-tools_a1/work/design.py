import json, math
from geom import *
from shapely.geometry import LineString, Point
from shapely.ops import unary_union

# parameters (frame)
A0 = 9.1      # unit0 east boundary (full width part)
A1 = 32.7     # unit1 west boundary
M  = 20.9     # unit2/unit3 boundary
CT = 9.15      # corridor lower t (between stairs)
S1E = 11.05   # stair1 SE face s
S1W = 13.65   # stair1 NW face s
S2E = 28.15   # stair2 SE face s
S2W = 30.74   # stair2 NW face s
TST = 7.78    # stair SW face t
STOTAL = 41.80

walls = []; labels = []; doors = []

def xy(st):
    p = to_xy(st); return [round(p[0],2), round(p[1],2)]

def clip_line(p1, p2, inset=0.12):
    # extend segment, intersect outline, trim inset from both ends -> endpoints in facade band
    a = np.array(to_xy(p1)); b = np.array(to_xy(p2))
    d = b-a; L = np.linalg.norm(d); d = d/L
    a2 = a - d*3; b2 = b + d*3
    ls = LineString([a2,b2])
    inter = ls.intersection(OUTLINE)
    if inter.is_empty: return [p1,p2]
    # get longest segment
    coords = []
    if inter.geom_type=='LineString': coords=[list(inter.coords)[0], list(inter.coords)[-1]]
    elif inter.geom_type=='MultiLineString':
        seg=max(inter.geoms, key=lambda g:g.length); coords=[list(seg.coords)[0],list(seg.coords)[-1]]
    else:
        return [p1,p2]
    aa=np.array(coords[0]); bb=np.array(coords[1])
    dd=bb-aa; LL=np.linalg.norm(dd); dd=dd/LL
    aa=aa+dd*inset; bb=bb-dd*inset
    return [[round(aa[0],2),round(aa[1],2)],[round(bb[0],2),round(bb[1],2)]]

def _ext(p, other):
    s,t=p; os,ot=other
    vert = abs(s-os)<1e-6
    horiz = abs(t-ot)<1e-6
    if vert:
        if t>11.0: t=15.0
        elif t<0.4: t=-1.0
        else: t = t+0.2 if t>=ot else t-0.2
        return (s,t)
    if horiz:
        if s<0.4: s=-1.0
        elif s>41.0: s=43.0
        else: s = s+0.2 if s>=os else s-0.2
        return (s,t)
    d=np.array([s-os,t-ot]); d=d/np.linalg.norm(d)
    return (s+d[0]*0.2, t+d[1]*0.2)

def W(pts, t, clip=False):
    fpts=[tuple(p) for p in pts]
    if len(fpts)==2:
        a=_ext(fpts[0],fpts[1]); b=_ext(fpts[1],fpts[0])
        path=[xy(a),xy(b)]
    else:
        path=[xy(p) for p in fpts]
    walls.append({"path":path,"thickness":t})

def L(st, typ, unit=None):
    d={"at":xy(st),"type":typ}
    if unit is not None: d["unit"]=unit
    labels.append(d)

def D(st, width, kind):
    doors.append({"at":xy(st),"width":width,"kind":kind})

def core_edge_wall(core_idx, i, j, t):
    c=CORES[core_idx]; coords=list(c.exterior.coords)
    p1=coords[i]; p2=coords[j]
    walls.append({"path":[[round(p1[0],2),round(p1[1],2)],[round(p2[0],2),round(p2[1],2)]],"thickness":t})

# ---------------- UNIT 0 (4.5-room) SE end ----------------
def unit0(a0=A0, mirror=False, unit=0):
    # mirror maps s -> STOTAL - s for unit1
    def ms(s): return STOTAL-s if mirror else s
    def P(s,t): return (ms(s), t)
    se = S1E if not mirror else S2W   # stair face s for entrance (in local coords)
    # boundary walls
    W([P(a0,-1),P(a0,TST)],0.15,clip=True)          # east boundary full-width part (to t7.78)
    W([P(a0,TST),P(S1E,TST)],0.15)                  # finger SW wall (vs unit2)
    # stair face wall (entrance) - use core edge
    if not mirror:
        core_edge_wall(0,4,3,0.2)   # stair1 SE face s=11.05
    else:
        core_edge_wall(1,5,6,0.2)   # stair2 NW face s=30.74
    # internal
    W([P(0,5.0),P(a0,5.0)],0.12)                    # bedrooms vs hall
    W([P(3.0,0),P(3.0,5.0)],0.12)
    W([P(6.0,0),P(6.0,5.0)],0.12)
    W([P(0,6.4),P(a0,6.4)],0.12)                    # hall vs living/bath/store
    W([P(5.6,6.4),P(5.6,9.6)],0.12)                 # living vs store
    W([P(5.6,9.6),P(5.6,12.4)],0.0)                 # living-kitchen open
    W([P(5.6,9.6),P(a0,9.6)],0.12)                  # kitchen vs bath/store
    W([P(7.4,6.4),P(7.4,9.6)],0.12)                 # bath vs store
    W([P(a0,TST),P(a0,12.4)],0.12)                  # vestibule west wall
    # labels
    L(P(1.5,2.5),'bedroom',unit); L(P(4.5,2.5),'bedroom',unit); L(P(7.5,2.5),'bedroom',unit)
    L(P(4.5,5.7),'corridor',unit)
    L(P(2.8,9.5),'living',unit)
    L(P(7.3,11.0),'kitchen',unit)
    L(P(8.2,8.0),'bathroom',unit)
    L(P(6.5,8.0),'storeroom',unit)
    L(P((a0+S1E)/2,9.5),'corridor',unit)
    # doors
    D(P(S1E,8.5),1.0,'entrance')
    for s in (1.5,4.5,7.5): D(P(s,5.0),0.8,'room')
    D(P(2.8,6.4),0.8,'room'); D(P(6.5,6.4),0.8,'room')
    D(P(a0,11.0),0.8,'room'); D(P(a0,8.0),0.8,'room')
    D(P(6.5,9.6),0.8,'room')

unit0(A0, False, 0)
unit0(STOTAL-A1, True, 1)

# ---------------- Public corridor between stairs ----------------
# corridor region: s in [S1W, S2E], t in [CT, facade]; walls at t=CT and ends open to stairs
W([(S1W,CT),(S2E,CT)],0.15)   # corridor SW wall (vs units 2/3)
L(((S1W+S2E)/2, (CT+12.3)/2),'corridor')

# ---------------- UNIT 2/3 (3.5-room) middle ----------------
def middle_unit(u, mirror):
    def P(s,t): return (STOTAL-s, t) if mirror else (s,t)
    # stair SW face wall (partA north)
    if not mirror: core_edge_wall(0,4,5,0.2)
    else: core_edge_wall(1,4,5,0.2)
    # east/west boundary with other middle unit at s=M (draw once, by unit2)
    if not mirror:
        W([(M,-1),(M,CT)],0.15)
    # internal walls
    W([P(A0,6.6),P(M,6.6)],0.12)          # rooms vs halls (full)
    W([P(11.4,0.0),P(11.4,6.6)],0.12)     # bed1/bed2
    W([P(S1W,0.0),P(S1W,6.6)],0.12)       # bed2/living (partA/partB)
    W([P(17.2,0.0),P(17.2,6.6)],0.12)     # living vs kitchen/bath
    W([P(17.2,3.4),P(M,3.4)],0.12)        # kitchen vs bath/store
    W([P(19.0,3.4),P(19.0,6.6)],0.12)     # bath/store
    # labels
    L(P(10.3,3.5),'bedroom',u); L(P(12.5,3.5),'bedroom',u)
    L(P(15.4,3.3),'living',u)
    L(P(19.0,1.7),'kitchen',u)
    L(P(18.1,5.0),'bathroom',u)
    L(P(19.9,5.0),'storeroom',u)
    L(P(18.5,7.8),'corridor',u)           # hallB entrance
    # doors
    D(P(18.5,CT),1.0,'entrance')
    D(P(10.3,6.6),0.8,'room'); D(P(12.5,6.6),0.8,'room')
    D(P(15.4,6.6),0.8,'room')             # hallB->living
    D(P(17.2,1.7),0.8,'room')             # living->kitchen
    D(P(18.1,6.6),0.8,'room')             # hallB->bath
    D(P(19.9,6.6),0.8,'room')             # hallB->store
middle_unit(2, False)
middle_unit(3, True)

# trim wall ends that lie outside the outline back into the facade band
from shapely.geometry import LineString as _LS, Point as _Pt
def _trim(w):
    p=w['path']
    if len(p)!=2: return w
    a=np.array(p[0],float); b=np.array(p[1],float)
    d=b-a; L=np.linalg.norm(d)
    if L<1e-9: return w
    d=d/L
    chord=_LS([a-d*4,b+d*4]).intersection(OUTLINE)
    if chord.is_empty: return w
    if chord.geom_type=='MultiLineString':
        chord=max(chord.geoms,key=lambda g:g.length)
    if chord.geom_type!='LineString': return w
    cc=list(chord.coords); c0=np.array(cc[0]); c1=np.array(cc[-1])
    if (c1-c0)@d<0: c0,c1=c1,c0
    na=a if OUTLINE.covers(_Pt(a)) else c0+d*0.10
    nb=b if OUTLINE.covers(_Pt(b)) else c1-d*0.10
    w['path']=[[round(na[0],2),round(na[1],2)],[round(nb[0],2),round(nb[1],2)]]
    return w
walls=[_trim(w) for w in walls]

layout={"facade":0.3,"walls":walls,"labels":labels,"doors":doors}
json.dump(layout, open('layout.json','w'), indent=1)
print('walls',len(walls),'labels',len(labels),'doors',len(doors))
