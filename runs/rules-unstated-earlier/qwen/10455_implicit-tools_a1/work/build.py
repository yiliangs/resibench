import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize
import geom

FAC = 0.30
OUT = geom.OUT_ST
CORES = geom.CORES_ST
INTERIOR = OUT.buffer(-FAC, join_style=2)

Z3L, Z3R = 8.35, 11.03
Z2L, Z2R = 25.26, 28.99
Z1L, Z1R = 43.42, 47.38
B_A = 19.11   # boundary U0/U3
B_B = 35.22   # boundary U4/U2
U = {5:(0.40,Z3L), 0:(Z3R,B_A), 3:(B_A,Z2L), 4:(Z2R,B_B), 2:(B_B,Z1L), 1:(Z1R,55.15)}
TARGET = {0:106,1:113,2:108,3:78,4:79,5:114}
ROOMS  = {0:4.5,1:5.5,2:4.5,3:3.5,4:3.5,5:5.5}
# lobby side: 'L' if lobby on left(a), 'R' if on right(b)
LOBBY_SIDE = {5:'R',0:'L',3:'R',4:'L',2:'R',1:'L'}

walls=[]; labels=[]; doors=[]
def _ext(path,ov=0.5):
    p=[np.array(q,dtype=float) for q in path]
    if len(p)>=2:
        d0=p[0]-p[1]; d0=d0/np.linalg.norm(d0); p[0]=p[0]+d0*ov
        dn=p[-1]-p[-2]; dn=dn/np.linalg.norm(dn); p[-1]=p[-1]+dn*ov
    return [tuple(q) for q in p]
def W(path,th,ext=True):
    pp=_ext(path) if ext else [(float(x),float(y)) for x,y in path]
    walls.append((pp,th))
def L(at,typ,unit=None): labels.append(((float(at[0]),float(at[1])),typ,unit))
def D(at,width,kind,direction): doors.append(((float(at[0]),float(at[1])),width,kind,tuple(direction)))
def room(x0,x1,y0,y1,typ,unit): L(((x0+x1)/2,(y0+y1)/2),typ,unit)

TB1=5.40; TB2=7.60   # bottom rooms / hall / top rooms
BOT=0.40
ELEV_SIDE={0,4}      # units whose entrance faces the lift shaft side of the lobby

def core_ring(poly,th=0.15):
    c=list(poly.exterior.coords)
    for i in range(len(c)-1): W([c[i],c[i+1]],th,ext=False)

def build():
    walls.clear(); labels.clear(); doors.clear()
    for t,p in CORES: core_ring(p,0.15)
    for (zl,zr) in [(Z3L,Z3R),(Z2L,Z2R),(Z1L,Z1R)]:
        W([(zl,-1.0),(zl,17.5)],0.20)
        W([(zr,-1.0),(zr,17.5)],0.20)
        L(((zl+zr)/2,2.5),'corridor',None)
    for b in [B_A,B_B]:
        W([(b,-1.0),(b,17.5)],0.20)
    for uid,(a,b) in U.items(): make_unit(uid,a,b)
    # stair landing doors to lobby
    stair_door(8.42,9.11,7.29)   # core3 landing bottom-left
    stair_door(26.43,27.16,7.23) # core2
    stair_door(46.37,47.11,7.30) # core1 landing bottom-right
    return walls,labels,doors

def stair_door(x0,x1,y):
    D(((x0+x1)/2,y),0.95,'room',(1,0))

def make_unit(uid,a,b):
    Lm=b-a; nr=ROOMS[uid]; side=LOBBY_SIDE[uid]
    top = 16.30 if uid in (5,1) else 14.36
    W([(a,TB1),(b,TB1)],0.12)
    W([(a,TB2),(b,TB2)],0.12)
    # hall = full length middle strip
    room(a,b,TB1,TB2,'corridor',uid)
    # entrance door on lobby side wall at hall height (below lift if lift-side)
    ey = 5.8 if uid in ELEV_SIDE else (TB1+TB2)/2
    ex = a if side=='L' else b
    D((ex,ey),1.0,'entrance',(0,1))
    # ---- bottom band: living/kitchen/bath/storage ----
    # ---- top band: bedrooms ----
    if nr==3.5:
        bf=[0.0,0.46,0.66,0.83,1.0]
        bt=['living','kitchen','bathroom','storeroom']
        nbed=2
    elif nr==4.5:
        bf=[0.0,0.42,0.60,0.76,1.0]
        bt=['living','kitchen','bathroom','storeroom']
        nbed=3
    else:
        bf=[0.0,0.40,0.56,0.70,0.84,1.0]
        bt=['living','kitchen','dining','bathroom','bathroom']
        nbed=4
    xs=[a+Lm*f for f in bf]
    for i in range(1,len(xs)-1):
        th=0.0 if bt[i-1]=='dining' or bt[i]=='dining' else 0.12
        W([(xs[i],-1.0),(xs[i],TB1)],th)
    for i,typ in enumerate(bt):
        room(xs[i],xs[i+1],BOT,TB1,typ,uid)
        D(((xs[i]+xs[i+1])/2,TB1),0.85,'room',(1,0))
    # bedrooms top
    bx=[a+Lm*i/nbed for i in range(nbed+1)]
    for i in range(1,nbed): W([(bx[i],TB2),(bx[i],17.5)],0.12)
    for i in range(nbed):
        room(bx[i],bx[i+1],TB2,top,'bedroom',uid)
        D(((bx[i]+bx[i+1])/2,TB2),0.85,'room',(1,0))

# ---------------- verifier ----------------
def wall_polygons(cut_doors=True):
    polys=[]
    for path,th in walls:
        if th<=0: continue
        ls=LineString(path)
        polys.append(ls.buffer(th/2.0, cap_style=2, join_style=2))
    u=unary_union(polys)
    if cut_doors:
        for (at,width,kind,d) in doors:
            d=np.array(d,dtype=float); d=d/np.linalg.norm(d)
            n=np.array([-d[1],d[0]])
            c=np.array(at)
            # rectangle along wall dir length width, across thickness+margin
            th=0.5
            p1=c-d*(width/2)-n*th; p2=c+d*(width/2)-n*th
            p3=c+d*(width/2)+n*th; p4=c-d*(width/2)+n*th
            u=u.difference(Polygon([p1,p2,p3,p4]))
    return u

def zero_lines():
    return [LineString(path) for path,th in walls if th<=0]

def faces():
    solids=unary_union([p for t,p in CORES])
    region=INTERIOR.difference(solids)
    for path,th in walls:
        if th<=0: continue
        buf=LineString(path).buffer(th/2.0,cap_style=2,join_style=2)
        region=region.difference(buf)
    for zl in zero_lines():
        region=region.difference(zl.buffer(0.0005))
    parts=[]
    def collect(g):
        if g.geom_type=='Polygon':
            if g.area>0.05: parts.append(g)
        elif g.geom_type in ('MultiPolygon','GeometryCollection'):
            for sub in g.geoms: collect(sub)
    collect(region)
    return parts

def label_face(parts):
    res=[]
    for (at,typ,uid) in labels:
        pt=Point(at)
        found=None
        for p in parts:
            if p.covers(pt): found=p; break
        res.append((typ,uid,found.area if found else None,found))
    return res

def measure():
    parts=faces()
    lf=label_face(parts)
    net={u:0.0 for u in U}
    print('--- rooms ---')
    for typ,uid,area,p in lf:
        flag='' if area else '  <<NO FACE'
        print(f'{typ:10s} u{str(uid):4s} {area if area else 0:7.2f}{flag}')
        if uid is not None and area: net[uid]+=area
    print('--- unit net vs target ---')
    for u in sorted(U):
        print(f'unit{u} rooms{ROOMS[u]} net {net[u]:7.2f} target {TARGET[u]}  diff {net[u]-TARGET[u]:+6.2f}')
    print('total net', round(sum(net.values()),2), 'target', sum(TARGET.values()))
    return net,parts,lf

def export_json(fname='/home/agent/work/layout.json'):
    def r2(p):
        q=geom.to_xy([p])[0]
        return [round(float(q[0]),2),round(float(q[1]),2)]
    out={'facade':FAC,'walls':[],'labels':[],'doors':[]}
    for path,th in walls:
        ls=LineString(path).intersection(OUT)
        segs=[]
        if ls.geom_type=='LineString': segs=[ls]
        elif ls.geom_type=='MultiLineString': segs=list(ls.geoms)
        for sg in segs:
            if sg.length<0.02: continue
            coords=[r2(c) for c in sg.coords]
            # dedupe consecutive
            dd=[coords[0]]
            for c in coords[1:]:
                if c!=dd[-1]: dd.append(c)
            if len(dd)>=2:
                out['walls'].append({'path':dd,'thickness':round(th,2)})
    for (at,typ,uid) in labels:
        d={'at':r2(at),'type':typ}
        if uid is not None: d['unit']=uid
        out['labels'].append(d)
    for (at,width,kind,d) in doors:
        out['doors'].append({'at':r2(at),'width':round(width,2),'kind':kind})
    json.dump(out,open(fname,'w'))
    return out

def connectivity():
    # faces with doors cut; check each unit's rooms join its lobby
    solids=unary_union([p for t,p in CORES])
    region=INTERIOR.difference(solids)
    wp=wall_polygons(True)
    region=region.difference(wp)
    parts=[]
    def collect(g):
        if g.geom_type=='Polygon':
            if g.area>0.2: parts.append(g)
        elif hasattr(g,'geoms'):
            for s in g.geoms: collect(s)
    collect(region)
    # map labels to component id
    comp={}
    for (at,typ,uid) in labels:
        pt=Point(at)
        for i,p in enumerate(parts):
            if p.covers(pt): comp[(typ,uid,at)]=i; break
    # group by unit
    from collections import defaultdict
    byunit=defaultdict(set)
    lobby_comp=set()
    for (typ,uid,at),i in comp.items():
        if uid is None: lobby_comp.add(i)
        else: byunit[uid].add(i)
    ok=True
    for uid,cs in byunit.items():
        if len(cs)!=1:
            print(f'unit{uid} rooms in {len(cs)} components (should be 1)'); ok=False
    print('lobby components',lobby_comp)
    print('connectivity OK' if ok else 'connectivity PROBLEM')
    return ok

if __name__=='__main__':
    build()
    print('walls',len(walls),'labels',len(labels),'doors',len(doors))
    measure()
    connectivity()
    geom.render(walls=[{'path':geom.to_xy(p).tolist(),'thickness':t} for p,t in walls],
                labels=[{'at':geom.to_xy([a])[0].tolist(),'type':ty,**({'unit':u} if u is not None else {})} for a,ty,u in labels],
                doors=[{'at':geom.to_xy([a])[0].tolist(),'width':w,'kind':k} for a,w,k,d in doors],
                fname='/home/agent/work/plan.svg')
    export_json()
    print('exported layout.json')
