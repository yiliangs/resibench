import json, math
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union
from geom import to_global, ol_poly, core_polys

FAC = 0.3
# rooms: (s0,s1,t0,t1,unit,type)  unit None = public corridor
rooms = []
open_edges = set()      # ('v',s,t0,t1) or ('h',t,s0,s1) zero-thickness
th_override = {}        # ('v',s,t0,t1)->th
doors = []              # (at_local,width,kind)
labels_extra = []

def R(s0,s1,t0,t1,unit,typ,label=True):
    rooms.append((s0,s1,t0,t1,unit,typ,label))
def OPEN_V(s,t0,t1): open_edges.add(('v',round(s,4),round(t0,4),round(t1,4)))
def OPEN_H(t,s0,s1): open_edges.add(('h',round(t,4),round(s0,4),round(s1,4)))
def THV(s,t0,t1,th): th_override[('v',round(s,4),round(t0,4),round(t1,4))]=th
def THH(t,s0,s1,th): th_override[('h',round(t,4),round(s0,4),round(s1,4))]=th
def D(at,w,kind): doors.append((at,w,kind))

# ================= UNIT 0 (SW, 2.5) =================
R(5.5,11.42,-3.7,0.375,0,'bedroom')
R(5.5,7.925,0.375,3.485,0,'bathroom')
R(5.5,7.925,3.485,7.0,0,'storeroom')
R(5.5,7.925,7.0,9.9,0,'storeroom')
R(7.925,11.42,0.375,1.925,0,'corridor')
R(7.925,11.42,1.925,9.9,0,'living')
R(11.42,14.045,3.485,9.9,0,'kitchen')
THH(0.375,5.5,11.42,0.3)                # embed shafts A,B
D((11.42,2.76),0.95,'entrance')
D((10.9,1.925),0.9,'room')
D((10.5,0.375),0.9,'room')
D((7.925,1.2),0.9,'room')
D((7.925,5.5),0.9,'room')
D((7.925,7.5),0.9,'room')
D((11.42,5.5),0.9,'room')

# ================= UNIT 1 (NW middle, 3.5) =================
R(14.045,17.575,-3.7,2.035,1,'bedroom')     # bed1 full depth
R(17.575,21.5,-3.7,0.6,1,'bedroom')         # bed2
R(17.575,21.5,0.6,2.035,1,'corridor')       # hallW
R(21.5,24.5,-2.43,-0.7,1,'bathroom')        # bath (rect)
R(21.5,24.5,-0.7,0.425,1,'corridor')        # hallDip
R(24.5,30.7,-2.43,2.035,1,'living')
R(30.7,33.715,-2.43,1.725,1,'kitchen')
OPEN_V(30.7,-2.43,1.725)                    # living-kitchen open
D((27.0,2.035),0.95,'entrance')
D((17.575,1.3),0.9,'room')
D((19.5,0.6),0.9,'room')
D((21.5,0.55),0.9,'room')
D((23.0,-0.7),0.9,'room')
D((24.5,0.0),0.9,'room')

# ================= UNIT 3 (SE middle, 4.5) =================
R(14.045,20.8,4.85,9.9,3,'bedroom')       # bed1
R(20.8,23.7,4.85,9.9,3,'bedroom')        # bed2
R(23.7,26.425,4.85,9.9,3,'bedroom')      # bed3
R(16.3,26.425,3.485,4.85,3,'corridor')    # hall
R(14.045,16.3,3.485,4.85,3,'bathroom')    # bath3 west end
R(26.425,33.83,3.485,7.425,3,'living')      # living rect
R(26.425,29.5,7.425,9.9,3,'kitchen')        # kitchen open
R(29.5,31.8,7.425,9.9,3,'bathroom')       # bath1
R(31.8,33.83,7.425,9.9,3,'bathroom')      # bath2
OPEN_H(7.425,26.425,29.5)                   # kitchen-living
D((27.5,3.485),0.95,'entrance')
D((17.5,4.85),0.9,'room')
D((22.2,4.85),0.9,'room')
D((25.0,4.85),0.9,'room')
D((26.425,4.1),0.9,'room')
D((16.3,4.1),0.9,'room')
D((30.6,7.425),0.9,'room')
D((32.8,7.425),0.9,'room')

# ================= UNIT 2 (NE end, 5.5) =================
R(34.005,36.68,3.14,4.3,2,'corridor')     # strip hall
R(34.005,36.68,4.3,9.9,2,'bedroom')       # bed4
R(36.68,40.0,3.0,4.3,2,'corridor')          # main hall
R(36.68,40.0,-2.76,3.0,2,'bedroom')         # bed2
R(36.68,38.8,4.3,6.5,2,'bathroom')        # bath1
R(38.8,40.0,4.3,6.5,2,'bathroom')         # bath2
R(36.68,41.5,6.5,9.9,2,'bedroom')         # bed3
R(40.0,42.8,-2.76,3.0,2,'kitchen')          # kitchen open to living
R(42.8,45.96,-2.76,3.0,2,'bedroom')         # bed1
R(40.0,45.96,3.0,6.5,2,'living')
R(41.5,45.96,6.5,9.9,2,'living',False)
OPEN_H(3.0,40.0,42.8)                       # kitchen-living open
D((35.0,3.14),0.95,'entrance')
D((36.48,3.7),1.0,'room')
D((35.3,4.3),0.9,'room')
D((37.5,3.0),0.9,'room')
D((37.5,4.3),0.9,'room')
D((39.4,4.3),0.9,'room')
D((41.5,7.5),0.9,'room')
D((44.3,3.0),0.9,'room')
D((40.0,3.7),0.9,'room')

# ================= PUBLIC CORRIDOR =================
R(11.52,21.5,2.035,3.485,None,'corridor')
R(21.5,24.5,0.425,3.485,None,'corridor',False)
R(24.5,32.0,2.035,3.485,None,'corridor',False)
R(30.7,33.93,1.725,3.485,None,'corridor',False)

# ================= auto walls =================
EPS=1e-6
def build_edges(axis):
    # axis 'v': edges at constant s; sides = left(s1==c), right(s0==c); span in t
    # axis 'h': edges at constant t; sides = bottom(t1==c), top(t0==c); span in s
    from collections import defaultdict
    neg=defaultdict(list); pos=defaultdict(list)
    for (s0,s1,t0,t1,u,ty,lb) in rooms:
        if axis=='v':
            neg[round(s1,4)].append((t0,t1,u))   # left side rect
            pos[round(s0,4)].append((t0,t1,u))   # right side rect
        else:
            neg[round(t1,4)].append((s0,s1,u))
            pos[round(t0,4)].append((s0,s1,u))
    coords=sorted(set(neg)|set(pos))
    out=[]
    for c in coords:
        L=neg.get(c,[]); Rr=pos.get(c,[])
        pts=sorted(set([x for a0,a1,u in L+Rr for x in (a0,a1)]))
        for i in range(len(pts)-1):
            a0,a1=pts[i],pts[i+1]
            if a1-a0<EPS: continue
            lu=set(u for b0,b1,u in L if b0<=a0+EPS and b1>=a1-EPS)
            ru=set(u for b0,b1,u in Rr if b0<=a0+EPS and b1>=a1-EPS)
            out.append((c,a0,a1,lu,ru))
    return out

def _match(d, axis, c, a0, a1):
    for (ax,cc,b0,b1),val in d.items():
        if ax==axis and abs(cc-c)<1e-6 and b0<=a0+1e-6 and b1>=a1-1e-6:
            return val
    return None

def thickness(lu,ru,key):
    axis,c,a0,a1=key
    ov=_match(th_override,axis,c,a0,a1)
    if ov is not None: return ov
    if _match({k:0.0 for k in open_edges},axis,c,a0,a1) is not None: return 0.0
    us=lu|ru
    if len(us)==1:
        u=list(us)[0]
        if u is None: return 0.0
        return 0.12
    if None in us: return 0.15
    return 0.2

merge_edges=set()
def MERGE_V(s,t0,t1): merge_edges.add(('v',round(s,4),round(t0,4),round(t1,4)))
def MERGE_H(t,s0,s1): merge_edges.add(('h',round(t,4),round(s0,4),round(s1,4)))
# living strips / hall extensions / corridor internals -> truly merged (no edge)

MERGE_H(6.5,41.5,45.96)   # unit2 living main-east

final_walls=[]
for axis in ('v','h'):
    for c,a0,a1,lu,ru in build_edges(axis):
        key=(axis,round(c,4),round(a0,4),round(a1,4))
        interior = bool(lu) and bool(ru)
        if not interior and _match(th_override,axis,c,a0,a1) is None:
            continue   # outer facade edge
        us=lu|ru
        if us==frozenset({None}):
            continue   # corridor internal -> merged
        if _match({k:0.0 for k in merge_edges},axis,c,a0,a1) is not None:
            continue   # merged same-room rects
        th=thickness(lu,ru,key)
        final_walls.append((axis,c,a0,a1,th))

# manual core-embedding / boundary walls (local polylines)
manual=[
 ([(11.42,-3.7),(11.42,3.485)],0.2),          # unit0 east vs stair1/corridor
 ([(14.045,-3.7),(14.045,2.035)],0.4),        # unit1 west embed shaft C
 ([(14.045,3.485),(14.045,9.9)],0.35),        # unit0kitchen/unit3 west
 ([(13.875,2.035),(21.5,2.035),(21.5,0.425),(24.5,0.425),(24.5,2.035),(30.7,2.035),(30.7,1.725),(33.93,1.725)],0.15),  # corridor NW continuous
 ([(11.52,3.485),(33.93,3.485)],0.15),        # corridor SE continuous
 ([(33.715,-2.43),(33.715,1.725)],0.45),      # unit1 east embed shaft D
 ([(33.83,3.275),(33.83,9.9)],0.2),           # unit3 east
 ([(36.48,-2.43),(36.48,3.14)],0.4),          # unit2 west embed shaft E
 ([(36.48,3.14),(36.48,9.9)],0.2),
 ([(33.93,3.14),(36.48,3.14)],0.2),           # stair2 SE
 ([(34.005,3.14),(34.005,4.9)],0.3),          # shaft F
 ([(21.5,-3.7),(21.5,-2.43)],0.15),         # seal unit1 bed2 east below bath
 ([(22.855,1.805),(22.855,4.485)],0.15),      # shaft G box
 ([(23.175,1.805),(23.175,4.485)],0.15),
 ([(22.855,1.805),(23.175,1.805)],0.15),
 ([(22.855,4.485),(23.175,4.485)],0.15),
]

def _extend(path, ext=0.06):
    p=list(path)
    if len(p)<2: return p
    import math
    def push(a,b):
        dx,dy=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dy)
        if L<1e-9: return a
        return (a[0]-dx/L*ext, a[1]-dy/L*ext)
    p[0]=push(p[0],p[1])
    p[-1]=push(p[-1],p[-2])
    return p

def emit():
    out={'facade':FAC,'walls':[],'labels':[],'doors':[]}
    seen=set()
    for kind,c,a0,a1,th in final_walls:
        if kind=='v':
            path=[(c,a0),(c,a1)]
        else:
            path=[(a0,c),(a1,c)]
        path=_extend(path)
        gp=[list(map(lambda v:round(v,2),to_global(p))) for p in path]
        out['walls'].append({'path':gp,'thickness':th})
    for path,th in manual:
        path=_extend(path)
        gp=[list(map(lambda v:round(v,2),to_global(p))) for p in path]
        out['walls'].append({'path':gp,'thickness':th})
    # labels: centroid of each room rect (local) -> but use representative point
    for (s0,s1,t0,t1,u,ty,lb) in rooms:
        if not lb: continue
        at=((s0+s1)/2,(t0+t1)/2)
        g=list(map(lambda v:round(v,2),to_global(at)))
        d={'at':g,'type':ty}
        if u is not None: d['unit']=u
        out['labels'].append(d)
    for at,w,kind in doors:
        g=list(map(lambda v:round(v,2),to_global(at)))
        out['doors'].append({'at':g,'width':w,'kind':kind})
    return out

if __name__=='__main__':
    out=emit()
    json.dump(out,open('/home/agent/work/layout.json','w'))
    print('rooms',len(rooms),'walls',len(out['walls']),'labels',len(out['labels']),'doors',len(out['doors']))
