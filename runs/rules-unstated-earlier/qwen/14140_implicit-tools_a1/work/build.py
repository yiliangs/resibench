import json, math
from collections import defaultdict
import numpy as np
from shapely.geometry import Polygon, LineString, Point, MultiLineString
from shapely.ops import polygonize, unary_union
from geom import DATA, OUTLINE, CORES, PROG, to_uv, to_xy

FACADE = 0.3
TW = 0.15   # demising / core / corridor wall
TP = 0.12   # internal partition

OUT_POLY = Polygon(OUTLINE)
OUT_BND = OUT_POLY.boundary
CORE_POLYS = []
CORE_RINGS = []
for c in CORES:
    pts = c['polygon'] if isinstance(c['polygon'], list) else c['polygon']['exterior']
    CORE_POLYS.append(Polygon(pts))
    CORE_RINGS.append(LineString(pts + [pts[0]]))
CORE_UNION = unary_union(CORE_POLYS)

# rooms: dict unit -> list of (u0,v0,u1,v1,type)
# open: set of frozenset pairs of room-ids that are open plan (0 thickness)
# corridor rooms have unit=None
ROOMS = []   # (u0,v0,u1,v1,type,unit,id)
OPEN = set()
DOORS = []   # (u,v,width,kind)

def room(u0,v0,u1,v1,typ,unit=None):
    rid=len(ROOMS)
    ROOMS.append((u0,v0,u1,v1,typ,unit,rid))
    return rid
def open_pair(a,b):
    OPEN.add(frozenset((a,b)))
def door(u,v,w,kind):
    DOORS.append((u,v,w,kind))

def edge_key(p,q):
    # quantize to 2dp in uv for matching
    a=(round(p[0],2),round(p[1],2)); b=(round(q[0],2),round(q[1],2))
    return frozenset((a,b)) if a!=b else None

def is_exterior(p,q):
    mid=((p[0]+q[0])/2,(p[1]+q[1])/2)
    mp=Point(to_xy(mid))
    return OUT_BND.distance(mp) < FACADE+0.12

def on_core(p,q):
    ls=LineString([to_xy(p),to_xy(q)])
    for ring in CORE_RINGS:
        if ls.length>0 and ring.intersection(ls).length > ls.length*0.8:
            return True
    return False

from shapely.geometry import box as sbox
def room_at(xy):
    p=Point(xy)
    for (u0,v0,u1,v1,typ,unit,rid) in ROOMS:
        a=to_xy((u0,v0)); b=to_xy((u1,v1))
        # use uv containment
        uv=to_uv(xy)
        if u0-1e-6<=uv[0]<=u1+1e-6 and v0-1e-6<=uv[1]<=v1+1e-6:
            return rid
    return None

def build_walls():
    lines=[]
    for (u0,v0,u1,v1,typ,unit,rid) in ROOMS:
        corners=[(u0,v0),(u1,v0),(u1,v1),(u0,v1)]
        for i in range(4):
            p=to_xy(corners[i]); q=to_xy(corners[(i+1)%4])
            if p!=q: lines.append(LineString([p,q]))
    noded=unary_union(lines)
    segs=[]
    if noded.geom_type=='LineString': segs=[noded]
    else: segs=list(noded.geoms)
    walls=[]
    for s in segs:
        c=list(s.coords)
        for i in range(len(c)-1):
            p=c[i]; q=c[i+1]
            mid=((p[0]+q[0])/2,(p[1]+q[1])/2)
            if OUT_BND.distance(Point(mid)) < FACADE+0.10:
                continue
            ls=LineString([p,q])
            skip=False
            for ring in CORE_RINGS:
                if ls.length>0 and ring.intersection(ls).length>ls.length*0.8:
                    skip=True; break
            if skip: continue
            dx=q[0]-p[0]; dy=q[1]-p[1]; ln=math.hypot(dx,dy)
            nx=-dy/ln*0.06; ny=dx/ln*0.06
            r1=room_at((mid[0]+nx,mid[1]+ny))
            r2=room_at((mid[0]-nx,mid[1]-ny))
            if r1 is None and r2 is None:
                continue
            u1=ROOMS[r1][5] if r1 is not None else 'X'
            u2=ROOMS[r2][5] if r2 is not None else 'X'
            if r1 is None or r2 is None or u1!=u2:
                t=TW
            else:
                t=0 if frozenset((r1,r2)) in OPEN else TP
            walls.append({"path":[[round(p[0],2),round(p[1],2)],[round(q[0],2),round(q[1],2)]],"thickness":t})
    for c in CORES:
        pts=c['polygon'] if isinstance(c['polygon'],list) else c['polygon']['exterior']
        walls.append({"path":[to_xy(to_uv(pp)) for pp in pts]+[to_xy(to_uv(pts[0]))],"thickness":TW})
    return walls

def build():
    walls=build_walls()
    # clean: drop zero-length, dedupe (keep max thickness)
    canon={}
    for w in walls:
        p=w['path']
        if len(p)<2 or p[0]==p[1]: continue
        k=tuple(tuple(q) for q in p)
        kr=k[::-1]
        key=min(k,kr)
        if key in canon:
            canon[key]['thickness']=max(canon[key]['thickness'],w['thickness'])
        else:
            canon[key]={"path":[list(q) for q in p],"thickness":w['thickness']}
    walls=list(canon.values())
    labels=[]
    for (u0,v0,u1,v1,typ,unit,rid) in ROOMS:
        cu=(u0+u1)/2; cv=(v0+v1)/2
        lab={"at":to_xy((cu,cv)),"type":typ}
        if unit is not None: lab["unit"]=unit
        labels.append(lab)
    doors=[{"at":to_xy((u,v)),"width":w,"kind":k} for (u,v,w,k) in DOORS]
    return {"facade":FACADE,"walls":walls,"labels":labels,"doors":doors}

def measure(model):
    interior=OUT_POLY.buffer(-FACADE)
    ib=interior.boundary
    wdata=[]
    half_bands=[]
    for w in model['walls']:
        ls=LineString(w['path']); wdata.append((ls,w['thickness']))
        if w['thickness']>0:
            half_bands.append(ls.buffer(w['thickness']/2,cap_style=2))
    band_u=unary_union(half_bands) if half_bands else None
    all_lines=unary_union([ib]+[ls for ls,_ in wdata]+CORE_RINGS)
    faces=list(polygonize(all_lines))
    res=[]; unit_area=defaultdict(float); unit_rooms=defaultdict(list)
    unlabeled=[]
    for f in faces:
        f=f.intersection(interior)
        if f.is_empty or f.area<1e-6: continue
        if f.geom_type=='MultiPolygon':
            f=max(f.geoms,key=lambda g:g.area)
        lab=None
        for Lb in model['labels']:
            if f.contains(Point(Lb['at'])):
                lab=Lb; break
        if lab is None:
            if f.area>0.3 and not CORE_UNION.contains(f.representative_point()):
                rp=f.representative_point()
                unlabeled.append((round(f.area,1),tuple(round(x,2) for x in to_uv((rp.x,rp.y)))))
            continue
        net=f.area
        if band_u is not None:
            net-=f.intersection(band_u).area
        res.append((lab,f.area,net))
        if 'unit' in lab:
            unit_area[lab['unit']]+=net
            unit_rooms[lab['unit']].append(lab['type'])
    return res,unit_area,unit_rooms,faces,unlabeled

def report(model):
    res,ua,ur,faces,unl=measure(model)
    print("=== labeled faces ===")
    for lab,fa,net in sorted(res,key=lambda r:(r[0].get('unit',-1),r[0]['type'])):
        print(f"  u{lab.get('unit','-'):>2} {lab['type']:<10} face={fa:6.2f} net={net:6.2f}")
    print("=== unit totals ===")
    for i,p in enumerate(PROG):
        types=ur[i]
        rc=types.count('living')+types.count('bedroom')+0.5*types.count('kitchen')
        flag='' if abs(ua[i]-p['net_area'])<3 and abs(rc-p['rooms'])<0.01 else '  <<<'
        print(f"  unit{i}: net={ua[i]:6.2f}/{p['net_area']}  rooms={rc}/{p['rooms']}  {types}{flag}")
    print("faces",len(faces),"labeled",len(res),"unlabeled>0.3:",unl)
    return res,ua,ur
