import json
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

inp = json.load(open('/home/agent/work/input.json'))
outline = Polygon(inp['outline'])
FAC = 0.3
interior = outline.buffer(-FAC, join_style=2)
cores = [Polygon(c['polygon']) for c in inp['cores']]
Y0, Y1 = -0.2, 11.7
X0, X1 = -0.2, 36.7
walls, labels, doors = [], [], []
def W(p,t): walls.append((p,t))
def L(x,y,ty,u=None): labels.append((x,y,ty,u))
def D(x,y,w,k): doors.append((x,y,w,k))

# ===== public corridor along south edge between stairs =====
CN = 2.0                      # corridor north wall centreline
W([[10.56,CN],[25.9,CN]],0.15)            # corridor north wall
# stair edge walls (also middle unit side walls / corridor ends)
W([[10.56,5.81],[10.59,0.59],[10.59,Y0]],0.15)   # stair1 east
W([[25.9,5.91],[25.93,0.69],[25.93,Y0]],0.15)    # stair2 west
W([[8.3,5.81],[10.56,5.81]],0.15)          # stair1 top (unit above meets core)
W([[25.9,5.92],[28.11,5.92]],0.15)         # stair2 top
D(10.58,1.2,1.0,'room')    # corridor -> stair1
D(25.91,1.3,1.0,'room')    # corridor -> stair2
L(18.0,1.2,'corridor')

# ===== west unit 0 (74) full height, entrance to stair1 =====
W([[8.3,Y1],[8.3,5.8],[8.34,0.57],[8.34,Y0]],0.15)  # east demising / stair1 west
D(8.32,3.0,1.0,'entrance')
W([[4.55,3.0],[4.55,Y1]],0.10)
W([[4.55,Y0],[4.55,3.1]],0.0)              # kitchen open to living
W([[X0,4.95],[4.55,4.95]],0.10)
W([[X0,8.05],[4.55,8.05]],0.10)
W([[4.55,3.0],[8.3,3.0]],0.10)
W([[6.15,7.15],[8.3,7.15]],0.10)
W([[6.15,7.15],[6.15,Y1]],0.10)
W([[6.15,9.3],[8.3,9.3]],0.10)
L(2.4,2.7,'living',0); L(2.4,6.5,'bedroom',0); L(2.4,9.5,'bedroom',0)
L(6.4,2.0,'kitchen',0); L(6.6,5.5,'corridor',0)
L(7.2,8.2,'bathroom',0); L(7.2,10.1,'balcony',0)
D(4.55,4.3,0.85,'room'); D(4.55,6.5,0.85,'room'); D(4.55,9.5,0.85,'room')
D(6.4,3.0,0.85,'room'); D(6.15,8.2,0.85,'room'); D(6.15,10.1,0.85,'room')

# ===== east unit 3 (73) full height, entrance to stair2 =====
W([[28.11,Y1],[28.11,5.92],[28.08,5.92],[28.11,0.7],[28.11,Y0]],0.15)
D(28.10,3.0,1.0,'entrance')
W([[31.85,2.7],[31.85,Y1]],0.10)
W([[31.85,Y0],[31.85,2.8]],0.0)            # kitchen open to living
W([[31.85,4.95],[X1,4.95]],0.10)
W([[31.85,8.05],[X1,8.05]],0.10)
W([[28.11,2.7],[31.85,2.7]],0.10)
W([[28.11,7.15],[30.25,7.15]],0.10)
W([[30.25,7.15],[30.25,Y1]],0.10)
W([[28.11,9.3],[30.25,9.3]],0.10)
L(34.0,2.7,'living',3); L(34.0,6.5,'bedroom',3); L(34.0,9.5,'bedroom',3)
L(30.0,2.0,'kitchen',3); L(29.8,5.5,'corridor',3)
L(29.2,8.2,'bathroom',3); L(29.2,10.1,'balcony',3)
D(31.85,4.3,0.85,'room'); D(31.85,6.5,0.85,'room'); D(31.85,9.5,0.85,'room')
D(30.0,2.7,0.85,'room'); D(30.25,8.2,0.85,'room'); D(30.25,10.1,0.85,'room')

# ===== middle split wall =====
W([[18.25,CN],[18.25,Y1]],0.15)

# ===== mid-west unit 1 (67) =====
SR=3.7
W([[13.5,SR],[18.175,SR]],0.10)            # south row | north rooms
W([[10.6,SR],[13.55,SR]],0.0)             # kitchen open to living
W([[14.0,SR],[14.0,Y1]],0.10)              # living | bedrooms
W([[14.0,6.8],[18.175,6.8]],0.10)          # bed1 | bed2
W([[13.5,CN],[13.5,SR]],0.10)              # kitchen | hall
W([[15.5,CN],[15.5,SR]],0.10)              # hall | bath
W([[10.56,9.0],[10.56,Y1]],0.10)           # loggia east wall
W([[8.3,9.0],[10.56,9.0]],0.10)            # loggia south wall
L(12.3,6.5,'living',1); L(16.0,5.2,'bedroom',1); L(16.0,8.5,'bedroom',1)
L(12.0,2.8,'kitchen',1); L(14.5,2.8,'corridor',1); L(16.8,2.8,'bathroom',1)
L(9.4,9.6,'balcony',1)
D(14.5,CN,1.0,'entrance')
D(13.5,2.8,0.85,'room')   # hall->kitchen
D(15.5,2.8,0.85,'room')   # hall->bath
D(14.5,SR,0.85,'room')    # hall->living
D(14.0,5.2,0.85,'room')   # living->bed1
D(14.0,8.5,0.85,'room')   # living->bed2
D(10.56,9.5,0.85,'room')  # living->loggia

# ===== mid-east unit 2 (66) mirror =====
W([[18.325,SR],[23.0,SR]],0.10)
W([[22.95,SR],[25.9,SR]],0.0)             # kitchen open to living
W([[22.5,SR],[22.5,Y1]],0.10)
W([[18.325,6.8],[22.5,6.8]],0.10)
W([[23.0,CN],[23.0,SR]],0.10)
W([[21.0,CN],[21.0,SR]],0.10)
W([[25.9,8.5],[25.9,Y1]],0.10)             # loggia west wall
W([[25.9,8.5],[28.11,8.5]],0.10)           # loggia south wall
L(24.2,6.5,'living',2); L(20.4,5.2,'bedroom',2); L(20.4,8.5,'bedroom',2)
L(24.4,2.8,'kitchen',2); L(22.0,2.8,'corridor',2); L(19.7,2.8,'bathroom',2)
L(27.0,9.5,'balcony',2)
D(22.0,CN,1.0,'entrance')
D(23.0,2.8,0.85,'room'); D(21.0,2.8,0.85,'room')
D(22.0,SR,0.85,'room')    # hall->living
D(22.5,5.2,0.85,'room'); D(22.5,8.5,0.85,'room')
D(25.9,9.5,0.85,'room')   # living->loggia

# ================= measure =================
wps=[LineString(p).buffer(t/2,cap_style=2,join_style=2) for p,t in walls if t>0]
zero=[LineString(p) for p,t in walls if t==0]
obs0=unary_union(wps+cores).buffer(0.03).buffer(-0.03)   # seal T-junction pinholes
free=interior.difference(obs0)
for z in zero: free=free.difference(z.buffer(0.03,cap_style=2))
faces=[g for g in (free.geoms if free.geom_type=='MultiPolygon' else [free]) if g.area>0.05]
print('faces',len(faces))
net={}
for x,y,ty,u in labels:
    hit=[f for f in faces if f.contains(Point(x,y))]
    if len(hit)!=1: print('LABEL BAD',ty,u,(x,y),len(hit)); continue
    a=hit[0].area; print('%-10s u=%s %6.2f'%(ty,u,a))
    if u is not None and ty!='balcony': net[u]=net.get(u,0)+a
for f in faces:
    if not any(f.contains(Point(x,y)) for x,y,_,_ in labels):
        print('UNLABELED %.2f %s'%(f.area,f.representative_point()))
print('--- net ---')
for pr in inp['programme']:
    u=pr['unit_index']; g=net.get(u,0); t=pr['net_area']
    print('unit %d target %d got %.2f diff %+.2f (%+.1f%%)'%(u,t,g,g-t,100*(g-t)/t))
# ================= connectivity check =================
import math
from shapely import affinity
from shapely.geometry import box as sbox
def door_rect(x,y,w):
    p=Point(x,y); best=None
    for path,t in walls:
        if t==0: continue
        ls=LineString(path); d=ls.distance(p)
        if d<t/2+0.03 and (best is None or d<best[0]): best=(d,ls,t)
    if best is None: print('DOOR OFF WALL',(x,y)); return None
    d,ls,t=best; s=ls.project(p)
    a=ls.interpolate(max(0,s-0.01)); b=ls.interpolate(min(ls.length,s+0.01))
    ang=math.degrees(math.atan2(b.y-a.y,b.x-a.x))
    r=sbox(-w/2,-(t/2+0.08),w/2,t/2+0.08)
    r=affinity.rotate(r,ang,origin=(0,0)); r=affinity.translate(r,x,y)
    return r
cuts=[door_rect(x,y,w) for x,y,w,k in doors]; cuts=[c for c in cuts if c]
obs=unary_union(wps+cores).difference(unary_union(cuts))
conn=interior.difference(obs)
comps=list(conn.geoms) if conn.geom_type=='MultiPolygon' else [conn]
print('--- connectivity (%d comps) ---'%len(comps))
for c in comps:
    us=sorted({(u,ty) for x,y,ty,u in labels if c.contains(Point(x,y))},key=str)
    print(' comp %.1f : %s'%(c.area,us))

out={'facade':FAC,
 'walls':[{'path':[[round(x,2),round(y,2)] for x,y in p],'thickness':t} for p,t in walls],
 'labels':[{'at':[x,y],'type':ty,**({'unit':u} if u is not None else {})} for x,y,ty,u in labels],
 'doors':[{'at':[x,y],'width':w,'kind':k} for x,y,w,k in doors]}
json.dump(out,open('/home/agent/work/layout.json','w'),indent=1)
