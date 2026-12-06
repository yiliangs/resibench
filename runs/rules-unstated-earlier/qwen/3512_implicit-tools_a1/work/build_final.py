import json, math
from shapely.geometry import Polygon, box, LineString, Point, MultiPolygon
from shapely.ops import unary_union
from shapely import affinity

TH = 29.5
inp = json.load(open('/home/agent/work/input.json'))
outline = Polygon(inp['outline'])
cores = [Polygon(c['polygon']) for c in inp['cores']]
def rot(g): return affinity.rotate(g, -TH, origin=(0,0))
def irot(g): return affinity.rotate(g, TH, origin=(0,0))
O = rot(outline); C = [rot(c) for c in cores]
interior = O.buffer(-0.3)
WU, EU = 5.64, 23.81
V0, V1 = -2.77, 9.16
WUe, EUe, V0e, V1e = 5.45, 24.0, -2.85, 9.3
import sys
a, cn = 8.0, 2.6
b = float(sys.argv[1]) if len(sys.argv)>1 else 22.0
c = float(sys.argv[2]) if len(sys.argv)>2 else 0.3

WALLS=[]; LABELS=[]; DOORS=[]
def w(p,t): WALLS.append((p,t))
def L(x,y,t,u=None): LABELS.append(((x,y),t,u))
def D(x,y,wd,k): DOORS.append(((x,y),wd,k))

# demising / public
w([(a,c),(b,c)],0.2)                # U0 north / corridor south / U1 south
w([(a,V0e),(a,cn)],0.2)             # U2 east boundary: storage|U0, hall|corridor
w([(a,cn),(12.69,cn)],0.2)          # corridor north / U2 mid-north south
w([(12.69,cn),(12.69,3.66)],0.2)    # landing west
w([(16.24,c),(16.24,2.25)],0.2)     # corridor east end (U1 entrance wall)
w([(b,-2.85),(b,c)],0.2)            # U0 east / dining west
# core walls
w([(14.89,2.25),(14.89,3.66)],0.12) # elevator west
w([(14.89,2.25),(16.24,2.25)],0.12) # elevator south
w([(16.24,2.25),(16.24,5.15)],0.12) # elevator + stair east
w([(14.89,3.585),(16.24,3.585)],0.15)# elevator/stair gap fill
w([(12.69,3.66),(16.24,3.66)],0.12) # stair south
w([(12.69,3.66),(12.69,8.98)],0.12) # stair west
w([(12.69,9.07),(14.76,9.07)],0.2)  # stair north gap fill
w([(14.76,5.15),(16.24,5.15)],0.12) # notch south
w([(14.76,5.15),(14.76,V1e)],0.12)  # notch west
# U2 internal
w([(a,cn),(a,V1e)],0.12)            # strip / mid-north
w([(WUe,-0.6),(a,-0.6)],0.12)       # bath / hall (strip)
w([(WUe,4.7),(a,4.7)],0.12)         # hall / bedroom (strip)
w([(a,5.6),(12.69,5.6)],0.0)        # kitchen / living open (mid-north)
# U0 internal
w([(9.8,V0e),(9.8,c)],0.12)         # bathroom / hall
w([(11.6,V0e),(11.6,c)],0.12)       # hall / kitchen
w([(14.5,-2.5),(14.5,c)],0.0)       # kitchen / living open
# U1 internal
w([(16.24,5.15),(16.24,V1)],0.12)   # notch storeroom / bedroom1
w([(19.5,c),(19.5,V1e)],0.12)       # west column / east
w([(16.24,2.6),(18.2,2.6)],0.12)    # hall / bathroom
w([(18.2,2.6),(18.2,5.0)],0.12)     # bathroom / hall extension
w([(16.24,5.0),(EUe,5.0)],0.12)     # bedrooms south
w([(19.5,3.6),(EUe,3.6)],0.0)       # living / kitchen open

# labels
L(11.0,1.5,'corridor')              # public
# U2
L(6.8,-1.7,'bathroom',2)
L(6.8,2.0,'corridor',2)
L(6.8,7.0,'bedroom',2)
L(10.3,4.0,'kitchen',2)
L(10.3,7.4,'living',2)
# U0
L(8.9,-1.2,'bathroom',0)
L(10.7,-1.2,'corridor',0)
L(13.0,-1.2,'kitchen',0)
L(17.8,-1.2,'living',0)
# U1
L(17.5,1.6,'corridor',1)
L(17.1,3.8,'bathroom',1)
L(15.5,7.2,'storeroom',1)
L(17.8,7.0,'bedroom',1)
L(22.0,7.0,'bedroom',1)
L(21.6,2.0,'living',1)
L(21.6,4.3,'kitchen',1)

# doors
D(8.0,1.5,1.0,'entrance')           # U2
D(10.7,c,1.0,'entrance')            # U0
D(16.24,1.5,1.0,'entrance')         # U1
D(13.6,3.66,1.0,'room')             # stair -> landing
D(14.89,2.9,0.9,'room')             # elevator -> landing
# U2
D(6.8,-0.6,0.8,'room')              # hall -> bathroom
D(6.8,4.7,0.85,'room')              # hall -> bedroom
D(8.0,4.0,0.85,'room')              # hall -> kitchen
# U0
D(9.8,-1.2,0.8,'room')              # hall -> bathroom
D(11.6,-1.2,0.85,'room')            # hall -> kitchen
# U1
D(19.5,1.9,0.85,'room')             # hall -> living
D(17.1,2.6,0.8,'room')              # hall -> bathroom
D(18.7,5.0,0.85,'room')             # hall -> bedroom1
D(21.6,5.0,0.85,'room')             # living -> bedroom2
D(16.24,7.0,0.8,'room')             # bedroom1 -> storeroom

# compute
bands = unary_union([LineString(p).buffer(t/2 if t>0 else 0.004, cap_style=2) for p,t in WALLS])
free = interior.difference(bands)
for cc in C: free = free.difference(cc)
polys = list(free.geoms) if isinstance(free,MultiPolygon) else [free]
unit_net={0:0,1:0,2:0}; unlabeled=[]; rooms=[]
for g in polys:
    if g.area < 0.05: continue
    lab=None
    for (at,t,u) in LABELS:
        if g.contains(Point(at)): lab=(t,u); break
    if lab is None:
        unlabeled.append((round(g.area,2),[round(v,2) for v in g.bounds]))
    else:
        t,u=lab
        if u is not None: unit_net[u]+=g.area
        rooms.append((t,u,round(g.area,2)))
for r in sorted(rooms,key=lambda x:(str(x[1]),x[0])): print(r)
print('UNIT NETS',{k:round(v,2) for k,v in unit_net.items()},'targets {0:37,1:65,2:56}')
print('UNLABELED',unlabeled)
print('num rooms',len(rooms))

# ---- export to original frame ----
def R(pt):
    x,y = irot(Point(pt)).coords[0]
    return [round(x,2), round(y,2)]
out = {"facade":0.3,
       "walls":[{"path":[R(p) for p in path],"thickness":t} for path,t in WALLS],
       "labels":[{"at":R(at),"type":t,**({"unit":u} if u is not None else {})} for at,t,u in LABELS],
       "doors":[{"at":R(at),"width":wd,"kind":k} for at,wd,k in DOORS]}
json.dump(out, open('/home/agent/work/layout.json','w'))
print('wrote layout.json')
