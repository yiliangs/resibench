import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

th = math.atan2(-1.69, 4.89)
c, s = math.cos(th), math.sin(th)
ox, oy = 21.29, 0.0
def fwd(p):
    x,y=p[0]-ox,p[1]-oy
    return (x*c+y*s, -x*s+y*c)
def inv(p):
    a,b=p
    return (round(ox+a*c-b*s,2), round(oy+a*s+b*c,2))
outline=[[9.21,4.18],[9.27,4.35],[9.29,4.42],[6.96,5.22],[6.87,4.99],[1.29,6.92],[1.28,6.91],[0.9,7.04],[1.49,8.74],[0.0,9.25],[0.15,9.68],[0.16,9.67],[1.14,12.52],[1.12,12.53],[1.26,12.9],[2.76,12.38],[3.98,15.91],[4.49,17.4],[5.45,20.17],[5.44,20.17],[5.45,20.21],[5.51,20.36],[4.33,20.77],[6.02,25.66],[7.04,25.31],[6.95,25.06],[14.28,22.53],[14.59,22.42],[14.6,22.43],[14.87,23.23],[15.89,22.87],[14.07,17.62],[15.14,17.25],[18.44,16.11],[23.33,14.42],[23.31,14.36],[25.69,13.53],[25.7,13.53],[25.72,13.59],[25.85,13.55],[25.51,12.56],[25.62,12.52],[25.49,12.13],[21.42,0.38],[21.29,0.0],[18.39,1.0],[18.39,0.98],[18.0,1.11],[18.09,1.37],[16.51,1.92],[15.75,2.18],[15.67,1.95],[15.16,2.12],[15.29,2.52],[15.8,2.34],[15.81,2.34],[16.27,3.67],[12.29,5.05],[9.81,5.91],[9.61,5.35],[9.34,4.57],[9.35,4.57],[9.86,4.39],[9.72,4.0]]
O=Polygon([fwd(p) for p in outline])
corepts=[
 [[14.42,11.2],[14.93,12.68],[16.44,12.16],[15.93,10.68]],
 [[16.82,12.22],[17.72,11.9],[17.17,10.32],[16.27,10.63],[16.76,12.04]],
 [[14.58,8.91],[14.75,8.99],[14.74,9.0],[14.78,9.11],[16.54,8.5],[16.53,8.48],[13.86,7.18],[12.57,9.85],[12.57,9.87],[14.35,9.25],[14.31,9.14],[14.38,9.0],[14.38,8.99],[14.58,8.92]]]
cores=[Polygon([fwd(p) for p in cp]) for cp in corepts]
FAC=0.45
walls=[];labels=[];doors=[]
def W(p,t):walls.append((p,t))
def L(a,ty,u=None):labels.append((a,ty,u))
def D(a,w,k):doors.append((a,w,k))

# core surround walls (rings); stair leaves door notch gap on top edge
elev=[fwd(p) for p in corepts[0]]
W(elev+[elev[0]],0.15)
shaft=[fwd(p) for p in corepts[1]]
W(shaft+[shaft[0]],0.15)
# stair ring: go around but skip the notch (top edge between s=-9.58 and -9.13)
st=[fwd(p) for p in corepts[2]]
W([(-7.269,6.46),(-9.368,4.359),(-11.459,6.461)],0.15)  # stair lower V (top open to corridor)

# ---- public corridor: horizontal t[6.55,8.30] s[-16.6,-7.05]; branch s[-15.15,-13.35] t[8.30,14.295]
W([(-16.6,6.55),(-11.46,6.55)],0.15)
W([(-9.13,6.55),(-8.2,6.55)],0.15)
W([(-16.6,8.30),(-15.15,8.30)],0.15)
W([(-13.35,8.30),(-8.2,8.30)],0.15)
W([(-16.6,6.55),(-16.6,8.30)],0.15)
W([(-8.2,6.55),(-8.2,8.30)],0.15)
W([(-15.15,8.30),(-15.15,14.295)],0.15)
W([(-13.35,8.30),(-13.35,14.295)],0.15)
W([(-15.15,14.295),(-13.35,14.295)],0.15)
L((-12.0,7.4),'corridor')
D((-16.0,6.55),1.0,'entrance')  # u0
D((-15.15,9.6),1.0,'entrance')  # u1
D((-13.35,9.6),1.0,'entrance')  # u2

# ---- UNIT 0  zone s[-21.56,-12.78] t[0,6.55]
W([(-21.56,6.55),(-12.2,6.55)],0.2)
W([(-12.2,1.83),(-12.2,6.55)],0.2)
W([(-16.8,0.0),(-16.8,6.55)],0.12)
W([(-21.56,4.3),(-12.2,4.3)],0.12)
W([(-19.4,4.3),(-19.4,6.55)],0.12)
W([(-15.4,4.3),(-15.4,6.55)],0.12)
W([(-15.4,3.0),(-12.2,3.0)],0.0)
W([(-15.4,3.0),(-15.4,4.3)],0.0)
W([(-21.56,1.79),(-21.56,5.65)],0.12)
L((-19.2,2.3),'bedroom',0)
L((-14.6,1.6),'living',0)
L((-14.0,3.6),'kitchen',0)
L((-16.1,5.5),'corridor',0)
L((-14.0,5.5),'bathroom',0)
L((-18.1,5.5),'storeroom',0)
L((-20.5,5.5),'storeroom',0)
L((-22.3,3.7),'storeroom',0)
D((-16.1,4.3),0.85,'room')
D((-15.4,5.4),0.85,'room')
D((-16.8,5.4),0.85,'room')
D((-20.5,4.3),0.85,'room')
D((-16.8,2.0),0.85,'room')
D((-21.56,3.0),0.85,'room')

# ---- UNIT 1
W([(-16.6,6.55),(-16.6,14.295)],0.12)
W([(-18.3,11.5),(-16.6,11.5)],0.12)
W([(-18.3,11.5),(-18.3,14.295)],0.12)
W([(-21.56,12.5),(-19.0,12.5)],0.0)
W([(-19.0,12.5),(-19.0,14.295)],0.0)
W([(-22.81,14.295),(-12.57,14.295)],0.12)   # arm south wall (doors cut)
W([(-17.3,14.295),(-17.3,19.1)],0.12)
W([(-14.0,14.295),(-14.0,19.1)],0.12)
L((-19.0,10.0),'living',1)
L((-15.9,10.0),'corridor',1)
L((-17.4,12.9),'bathroom',1)
L((-20.3,13.4),'kitchen',1)
L((-19.6,16.4),'bedroom',1)
L((-15.6,16.4),'bedroom',1)
L((-13.3,16.4),'balcony',1)
D((-16.6,10.0),0.85,'room')
D((-16.6,12.9),0.85,'room')
D((-18.6,14.295),0.85,'room')
D((-15.9,14.295),0.85,'room')
D((-14.0,16.4),0.95,'room')

# ---- UNIT 2  living L wraps elevator N, beds N, hall wraps cores, dining+kitchen lower-east
W([(-10.15,8.30),(-10.15,10.0)],0.12)  # living main east / hall west lower
W([(-10.15,10.0),(-8.55,10.0)],0.12)   # living extension south / hall (door)
W([(-8.55,10.0),(-8.55,14.4)],0.12)    # living extension east / bed1 (door)
W([(-4.5,10.0),(-4.5,14.4)],0.12)      # bed1 / bed2
W([(-1.5,-0.1),(-1.5,14.4)],0.15)      # east loggia west
W([(-8.55,10.0),(-1.5,10.0)],0.12)     # bed row south / hall+bath
W([(-7.26,8.30),(-7.26,10.0)],0.12)    # bath west
W([(-5.3,8.30),(-5.3,10.0)],0.12)      # bath east
W([(-7.26,8.30),(-5.3,8.30)],0.12)     # bath south
W([(-13.35,8.30),(-10.15,8.30)],0.12)  # living south / corridor
W([(-9.13,6.48),(-7.27,6.48)],0.15)    # stair top wall east (corridor side open west)
W([(-8.2,7.10),(-1.5,7.10)],0.12)      # passage / dining+kitchen+balcony
W([(-8.2,7.10),(-8.2,8.30)],0.12)      # passage west
W([(-10.6,6.0),(-8.2,6.0)],0.12)       # dining north / balcony
W([(-7.27,6.0),(-6.5,6.0)],0.12)       # connector south / dining
W([(-6.5,6.0),(-6.5,7.10)],0.12)       # connector east
W([(-7.27,6.0),(-7.27,7.10)],0.12)     # connector west (stair east)
W([(-7.0,1.83),(-7.0,6.0)],0.12)       # dining / kitchen
W([(-4.9,0.0),(-4.9,6.0)],0.12)        # kitchen / lower balcony
W([(-7.0,6.0),(-4.9,6.0)],0.12)        # kitchen north
W([(-10.6,1.83),(-10.6,6.0)],0.12)     # storeroom,dining / west
W([(-12.2,5.0),(-10.6,5.0)],0.12)      # storeroom north
L((-11.7,11.5),'living',2)
L((-6.5,12.2),'bedroom',2)
L((-3.0,12.2),'bedroom',2)
L((-6.0,9.2),'bathroom',2)
L((-3.0,9.2),'corridor',2)
L((-9.0,4.0),'dining',2)
L((-5.9,4.0),'kitchen',2)
L((-2.7,4.5),'balcony',2)
L((-11.4,3.5),'storeroom',2)
L((-0.7,7.0),'balcony',2)
D((-8.55,12.2),0.85,'room')   # living->bed1
D((-9.3,10.0),0.85,'room')    # living->hall
D((-4.6,10.0),0.85,'room')    # bed1->hall
D((-3.0,10.0),0.85,'room')    # bed2->hall
D((-6.0,8.30),0.85,'room')    # bath->passage
D((-7.1,6.0),0.85,'room')     # dining->connector
D((-7.0,4.0),1.3,'room')      # dining->kitchen
D((-4.9,4.0),0.95,'room')     # kitchen->lower balcony
D((-1.5,12.2),0.95,'room')    # bed2->east loggia
D((-10.6,3.5),0.85,'room')    # storeroom->dining
D((-2.7,7.10),0.95,'room')    # passage->lower balcony

# ---- build/check
def wpoly(path,t):
    return LineString(path).buffer(max(t/2.0,0.004),cap_style=2,join_style=2)
facband=O.difference(O.buffer(-FAC))
wu=unary_union([facband]+[wpoly(p,t) for p,t in walls]+cores)
free=O.difference(wu)
rooms=[g for g in (free.geoms if hasattr(free,'geoms') else [free]) if g.area>0.05]
def assign(pt):
    for r in rooms:
        if r.contains(Point(pt)):return r
    return None
used=set();net={0:0,1:0,2:0};pub=0
for at,ty,u in labels:
    r=assign(at)
    if r is None:print("!! label miss",at,ty,u);continue
    if id(r) in used: print("!! dup label",at,ty,u)
    used.add(id(r))
    if u is not None and ty!='balcony':net[u]+=r.area
    if ty=='corridor' and u is None:pub+=r.area
    print(f"{ty:10s} u{str(u):4s} {r.area:6.2f}  {at}")
print("NET",{k:round(v,2) for k,v in net.items()},"targets 57/83/82")
print("public corridor",round(pub,2),"share%",round(pub/O.area*100,2))
unused=sum(r.area for r in rooms if id(r) not in used)
print("unused",round(unused,2),"coverage%",round((O.area-unused)/O.area*100,2))
out={"facade":FAC,
 "walls":[{"path":[inv(p) for p in path],"thickness":t} for path,t in walls],
 "labels":[{"at":inv(at),"type":ty,**({"unit":u} if u is not None else {})} for at,ty,u in labels],
 "doors":[{"at":inv(at),"width":w,"kind":k} for at,w,k in doors]}
json.dump(out,open('/home/agent/work/layout.json','w'),indent=1)
print("wrote layout.json ; rooms:",len(rooms))
