import json, math, numpy as np
from shapely.geometry import Polygon, LineString, Point, box, MultiPolygon
from shapely.ops import unary_union, polygonize
from shapely import affinity
from geom import D, uv, xy, a, b, O

FACADE = 0.3
T_DEM = 0.2      # demising / core walls
T_INT = 0.12     # internal room walls

outline_uv = Polygon([uv(p) for p in D['outline']])
cores_uv = [Polygon([uv(p) for p in c['polygon']]) for c in D['cores']]
core_union = unary_union(cores_uv)

# ---- tunable boundaries ----
P = dict(
    a0=7.46,          # U_A main right (=stair1 left)
    land1_v=3.50,     # landing1 bottom (U_A ext top)
    b1=16.70,         # U_B | U_C
    b2=35.90,         # U_D | U_E
    a3=45.70,         # landing3ext | U_F
)

walls = []   # (path_uv list, thickness)
labels = []  # (u,v,type,unit or None)
doors = []   # (u,v,width,kind)

def W(path, t):
    walls.append((path, t))
def L(u,v,t,unit=None):
    labels.append((u,v,t,unit))
def Door(u,v,w,kind):
    doors.append((u,v,w,kind))

VLO, VHI = -5.0, 13.0   # demising walls span beyond outline (clipped)

def demising(u, v0=VLO, v1=VHI, t=T_DEM):
    W([(u,v0),(u,v1)], t)

# ================= demising / core walls =================
# stair1 block u[7.46,10.4]; stair2 u[24.65,27.61]; stair3 u[42.22,45.2]
s1l,s1r = 7.46,10.40
s2l,s2r = 24.65,27.61
s3l,s3r = 42.22,45.20
s1bot, s2bot, s3bot = 5.77, 3.54, 5.84
s1top, s2top, s3top = 11.78, 9.53, 11.83

demising(s1l, P['land1_v'], VHI)          # U_A main | landing1+stair1 (v<land1_v is U_A continuous)
demising(s1r)                              # stair1slab | U_B
demising(P['b1'])                          # U_B | U_C
demising(s2l)                              # U_C | landing2+stair2
demising(s2r)                              # landing2+stair2 | U_D
demising(P['b2'])                          # U_D | U_E
demising(s3l)                              # U_E | landing3+stair3
demising(s3r, s3bot, s3top)                # stair3 | landing3ext (core wall)
demising(P['a3'])                          # landing3ext | U_F
# landing1 bottom wall (U_A ext | landing1)
W([(s1l,P['land1_v']),(s1r,P['land1_v'])], T_DEM)
# core bottom walls (landing | stair) + stair doors
W([(s1l,s1bot),(s1r,s1bot)], T_DEM); Door(8.90,s1bot,0.95,'room')
W([(s2l,s2bot),(s2r,s2bot)], T_DEM); Door(26.10,s2bot,0.95,'room')
W([(s3l,s3bot),(s3r,s3bot)], T_DEM); Door(43.70,s3bot,0.95,'room')

# entrance doors (unit corridor -> landing)
Door(8.90,P['land1_v'],0.95,'entrance')   # U_A
Door(s1r,5.10,0.95,'entrance')            # U_B
Door(s2l,2.90,0.95,'entrance')            # U_C
Door(s2r,2.90,0.95,'entrance')            # U_D
Door(s3l,5.10,0.95,'entrance')            # U_E
Door(P['a3'],5.10,0.95,'entrance')        # U_F

# public landing labels
L(8.90,5.05,'corridor')        # landing1
L(26.10,1.20,'corridor')       # landing2
L(43.70,3.00,'corridor')       # landing3 (+ext)

# ================= unit room generator =================
def unit(uid, u0, u1, vc0, vc1, above, below, above_u=None, below_u=None, extra=None):
    """above/below: list of (u_start,u_end,type). corridor band [vc0,vc1].
    above_u/below_u: (start,end) extent of rows (default u0,u1)."""
    au0,au1 = above_u if above_u else (u0,u1)
    bu0,bu1 = below_u if below_u else (u0,u1)
    # corridor walls
    W([(au0,vc1),(au1,vc1)], T_INT)
    W([(bu0,vc0),(bu1,vc0)], T_INT)
    # corridor label
    L((u0+u1)/2,(vc0+vc1)/2,'corridor',uid)
    # above rooms
    for i,(s,e,t) in enumerate(above):
        if i>0:
            W([(s,vc1),(s,VHI)], T_INT)
        L((s+e)/2,(vc1+ (9.76 if (s+e)/2>17.5 and (s+e)/2<35 else 12.0))/2, t, uid)
        Door((s+e)/2,vc1,0.85,'room')
    # below rooms
    for i,(s,e,t) in enumerate(below):
        if i>0:
            W([(s,VLO),(s,vc0)], T_INT)
        L((s+e)/2,(vc0+(-1.8))/2, t, uid)
        Door((s+e)/2,vc0,0.85,'room')

# ---- U_A : 4.5 (unit4, 93) main u[0,7.46] + ext u[7.46,10.4] below landing1 ----
# corridor v[3.0,4.3] across u[0,10.4]
unit(4, 0.0, s1r, 2.40, P['land1_v'],
     above=[(0.0,3.80,'living'),(3.80,5.60,'bedroom'),(5.60,7.46,'bedroom')],
     below=[(0.0,1.80,'storeroom'),(1.80,3.60,'bathroom'),(3.60,5.80,'kitchen'),(5.80,7.46,'bathroom'),(7.46,10.40,'bedroom')],
     above_u=(0.0,7.46), below_u=(0.0,s1r))
# fix corridor label/extent for U_A (corridor spans to 10.4)
# (unit() used u0=0,u1=10.4 for corridor label center; corridor walls above_u only to 7.46, below_u to 10.4)

# ---- U_B : 3.5 (unit0, 73) u[10.4,b1] corridor v[4.5,5.77] ----
unit(0, s1r, P['b1'], 4.50, s1bot,
     above=[(10.40,13.60,'living'),(13.60,P['b1'],'bedroom')],
     below=[(10.40,13.00,'bedroom'),(13.00,14.90,'kitchen'),(14.90,P['b1'],'bathroom')])

# ---- U_C : 4.5 (unit3, 92) u[b1,24.65] corridor v[2.3,3.54] ----
unit(3, P['b1'], s2l, 2.30, s2bot,
     above=[(P['b1'],19.40,'living'),(19.40,21.90,'bedroom'),(21.90,s2l,'bedroom')],
     below=[(P['b1'],19.20,'bedroom'),(19.20,21.20,'kitchen'),(21.20,22.90,'bathroom'),(22.90,s2l,'storeroom')])

# ---- U_D : 4.5 (unit5, 92) u[27.61,b2] corridor v[2.3,3.54] ----
unit(5, s2r, P['b2'], 2.30, s2bot,
     above=[(s2r,30.40,'living'),(30.40,33.00,'bedroom'),(33.00,P['b2'],'bedroom')],
     below=[(s2r,30.20,'bedroom'),(30.20,32.20,'kitchen'),(32.20,33.90,'bathroom'),(33.90,P['b2'],'storeroom')])

# ---- U_E : 3.5 (unit1, 73) u[b2,42.22] corridor v[4.5,5.84] ----
unit(1, P['b2'], s3l, 4.50, s3bot,
     above=[(P['b2'],38.90,'living'),(38.90,s3l,'bedroom')],
     below=[(P['b2'],38.30,'bedroom'),(38.30,40.20,'kitchen'),(40.20,s3l,'bathroom')])

# ---- U_F : 3.5 (unit2, 73) u[a3,52.6] corridor v[4.5,5.84] ----
unit(2, P['a3'], 52.60, 4.50, s3bot,
     above=[(P['a3'],49.30,'living'),(49.30,52.60,'bedroom')],
     below=[(P['a3'],48.70,'bedroom'),(48.70,50.60,'kitchen'),(50.60,52.60,'bathroom')])

# ================= simulation =================
def wall_band(path, t):
    if t<=0:
        return LineString(path).buffer(0.0005, cap_style=3)
    return LineString(path).buffer(t/2.0, cap_style=2, join_style=2)

def simulate(verbose=True):
    facade_band = outline_uv.difference(outline_uv.buffer(-FACADE))
    bands = [wall_band(p,t) for p,t in walls]
    wall_union = unary_union(bands)
    free = outline_uv.difference(facade_band).difference(core_union).difference(wall_union)
    # split into components
    comps = []
    for g in (free.geoms if free.geom_type=='MultiPolygon' else [free]):
        if g.area>0.05:
            comps.append(g)
    # assign labels
    unit_area = {}
    unassigned=[]
    comp_info=[]
    for c in comps:
        found=None
        for (u,v,t,uid) in labels:
            if c.contains(Point(u,v)) or c.buffer(0.02).contains(Point(u,v)):
                found=(t,uid); break
        if found is None:
            unassigned.append((round(c.area,2), c.centroid.coords[0]))
        else:
            t,uid=found
            comp_info.append((t,uid,round(c.area,2)))
            if uid is not None:
                unit_area[uid]=unit_area.get(uid,0)+c.area
    if verbose:
        print('--- spaces ---')
        for t,uid,ar in sorted(comp_info,key=lambda x:(str(x[1]),x[0])):
            print(f'  unit={str(uid):5s} {t:10s} {ar:6.2f}')
        print('--- unassigned (unused) ---', [(a,(round(p[0],2),round(p[1],2))) for a,p in unassigned])
        print('--- unit net areas ---')
        targets={0:73,1:73,2:73,3:92,4:93,5:92}
        for uid in sorted(targets):
            print(f'  unit{uid}: {unit_area.get(uid,0):6.2f}  target {targets[uid]}  diff {unit_area.get(uid,0)-targets[uid]:+6.2f}')
        print('  public corridor total', round(sum(ar for t,uid,ar in comp_info if uid is None),2))
    return unit_area, comps, comp_info, unassigned

def door_cut(u,v,w):
    # find wall segment containing point, cut rectangle along it
    pt=Point(u,v)
    best=None;bd=1e9
    for path,t in walls:
        if t<=0: continue
        ls=LineString(path)
        d=ls.distance(pt)
        if d<bd:
            bd=d;best=(path,t)
    if best is None or bd>0.3:
        return None
    path,t=best
    # nearest segment direction
    seg=None;sd=1e9
    for i in range(len(path)-1):
        s=LineString([path[i],path[i+1]])
        dd=s.distance(pt)
        if dd<sd:
            sd=dd;seg=(path[i],path[i+1])
    import numpy as np
    p0=np.array(seg[0]);p1=np.array(seg[1]);d=p1-p0;d=d/np.linalg.norm(d)
    n=np.array([-d[1],d[0]])
    c=np.array([u,v])
    hw=w/2; ht=t/2+0.05
    corners=[c-d*hw-n*ht,c+d*hw-n*ht,c+d*hw+n*ht,c-d*hw+n*ht]
    return Polygon(corners)

def connectivity():
    facade_band = outline_uv.difference(outline_uv.buffer(-FACADE))
    bands=[wall_band(p,t) for p,t in walls]
    wu=unary_union(bands)
    # cut ROOM doors only
    cuts=[door_cut(u,v,w) for (u,v,w,k) in doors if k=='room']
    cuts=[c for c in cuts if c]
    wu2=wu.difference(unary_union(cuts))
    free=outline_uv.difference(facade_band).difference(core_union).difference(wu2)
    comps=[g for g in (free.geoms if free.geom_type=='MultiPolygon' else [free]) if g.area>0.05]
    def comp_of(u,v):
        for i,c in enumerate(comps):
            if c.buffer(0.02).contains(Point(u,v)): return i
        return -1
    ok=True
    from collections import defaultdict
    unit_comps=defaultdict(set)
    for (u,v,t,uid) in labels:
        if uid is None: continue
        ci=comp_of(u,v)
        unit_comps[uid].add(ci)
    for uid,cs in unit_comps.items():
        if len(cs)!=1 or -1 in cs:
            print(f'  !! unit{uid} rooms not connected: comps {cs}'); ok=False
    # check no component mixes two units
    comp_units=defaultdict(set)
    for (u,v,t,uid) in labels:
        if uid is None: continue
        comp_units[comp_of(u,v)].add(uid)
    for ci,us in comp_units.items():
        if len(us)>1:
            print(f'  !! component {ci} mixes units {us}'); ok=False
    # entrance doors: corridor side and landing side must differ pre-cut (i.e., door on wall)
    print('  connectivity OK' if ok else '  connectivity FAIL')
    return ok

def room_sizes():
    unit_area, comps, comp_info, unassigned = simulate(verbose=False)
    from collections import defaultdict
    mn=defaultdict(lambda:1e9)
    for t,uid,ar in comp_info:
        if uid is None: continue
        mn[t]=min(mn[t],ar)
    print('--- min room size by type ---', {k:round(v,2) for k,v in mn.items()})

def clip_path(path):
    ls=LineString(path)
    inter=ls.intersection(outline_uv)
    segs=[]
    if inter.is_empty: return []
    if inter.geom_type=='LineString':
        segs=[list(inter.coords)]
    elif inter.geom_type=='MultiLineString':
        segs=[list(g.coords) for g in inter.geoms if g.length>0.02]
    return segs

def export(fname='/home/agent/work/layout.json'):
    out_walls=[]
    for path,t in walls:
        for seg in clip_path(path):
            pts=[[round(xy(u,v)[0],2),round(xy(u,v)[1],2)] for u,v in seg]
            # dedupe consecutive
            dd=[pts[0]]
            for p in pts[1:]:
                if p!=dd[-1]: dd.append(p)
            if len(dd)>=2:
                out_walls.append({'path':dd,'thickness':t})
    out_labels=[]
    for u,v,t,uid in labels:
        x,y=xy(u,v)
        d={'at':[round(x,2),round(y,2)],'type':t}
        if uid is not None: d['unit']=uid
        out_labels.append(d)
    out_doors=[]
    for u,v,w,k in doors:
        x,y=xy(u,v)
        out_doors.append({'at':[round(x,2),round(y,2)],'width':w,'kind':k})
    obj={'facade':FACADE,'walls':out_walls,'labels':out_labels,'doors':out_doors}
    json.dump(obj,open(fname,'w'))
    print('exported', fname, 'walls',len(out_walls),'labels',len(out_labels),'doors',len(out_doors))
    return obj

if __name__=='__main__':
    simulate()
    room_sizes()
    connectivity()
    export()
