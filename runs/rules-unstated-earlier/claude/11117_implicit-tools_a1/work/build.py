import json,math,numpy as np
from shapely.geometry import Polygon,box,LineString,Point,MultiLineString
from shapely.ops import unary_union,linemerge,polygonize,polylabel
from shapely import affinity
d=json.load(open('in.json'))
P1=np.array([12.94,55.25]);P2=np.array([42.35,7.76])
u=(P2-P1)/np.linalg.norm(P2-P1); v=np.array([-u[1],u[0]])
O=np.array([0.4,47.75])
def loc(p): q=np.array(p)-O; return (float(q@u),float(q@v))
def glob(p): g=O+p[0]*u+p[1]*v; return [round(float(g[0]),2),round(float(g[1]),2)]
OUT=Polygon([loc(p) for p in d['outline']])
FAC=0.3; TD=0.25; TP=0.1
X0E=8.6
def R(a0,a1,b0,b1): return box(min(a0,a1),b0,max(a0,a1),b1)
def U(*rs): return unary_union(rs)
N=14.9; S=-1.0; W=-0.5
rooms=[]  # (unit, type, poly)
# ---- half A
def unitA0(e=X0E):
    return [('living',R(W,5.4,S,5.6)),('kitchen',R(5.4,e,S,3.4)),('bathroom',R(5.4,e,3.4,5.6)),
     ('corridor',U(R(3.4,e,5.6,7.9),R(3.4,5.4,7.9,10.0))),('bedroom',R(W,3.4,5.6,10.0)),
     ('bathroom',R(5.4,e,7.9,10.0)),('bedroom',R(W,4.4,10.0,N)),('bedroom',R(4.4,e,10.0,N))]
def unitA1(s=X0E):
    return [('bedroom',R(s,12.6,S,4.2)),('bathroom',R(s,11.4,4.2,6.6)),('corridor',R(11.4,14.0,4.2,6.6)),
     ('storeroom',R(14.0,15.4,4.2,6.6)),('kitchen',R(15.4,19.8,4.2,6.6)),('living',R(12.6,19.8,S,4.2))]
def unitA2(cb):
    return [('bedroom',R(19.5,23.3,cb,N)),('corridor',U(R(20.5,25.0,6.6,cb),R(23.3,25.0,cb,11.0))),
     ('bedroom',R(23.3,28,11.0,N)),('bathroom',R(25.0,28,8.6,11.0)),('storeroom',R(25.0,28,6.6,8.6)),
     ('kitchen',R(23.3,28,4.4,6.6)),('living',R(23.3,28,S,4.4)),('bathroom',R(19.8,21.8,4.6,6.6)),
     ('bedroom',U(R(19.8,23.3,S,4.6),R(21.8,23.3,4.6,6.6)))]
def corrA(e,cb,cx): return U(R(e,20.5,6.6,cb),R(e,cx,cb,N))
M=lambda g: affinity.scale(g,xfact=-1,yfact=1,origin=(28,0))
cbA=8.89; cbB=8.92
for t,p in unitA0(): rooms.append((0,t,p))
for t,p in unitA1(): rooms.append((1,t,p))
for t,p in unitA2(cbA): rooms.append((2,t,p))
for t,p in unitA2(cbB): rooms.append((5,t,M(p)))
for t,p in unitA1(): rooms.append((3,t,M(p)))
for t,p in unitA0(): rooms.append((4,t,M(p)))
rooms.append((None,'corridor',corrA(X0E,cbA,13.89)))
rooms.append((None,'corridor',M(corrA(X0E,cbB,56-42.21))))
coreA=R(13.89,19.5,cbA,N); coreB=R(36.57,42.21,cbB,N)
# fix unit5 pocket edge to 36.57 : mirrored 19.5 -> 36.5
fixed=[]
for un,t,p in rooms:
    if un==5: p=p.difference(coreB).union(R(36.4,36.57,cbB,N)) if p.intersects(R(36.4,36.6,cbB+0.01,N)) else p
    fixed.append((un,t,p))
rooms=fixed
rooms=[(un,t,p.intersection(OUT)) for un,t,p in rooms]
OPEN={(0,'living','kitchen'),(1,'living','kitchen'),(2,'living','kitchen')}
def isopen(r1,r2):
    if r1[0]!=r2[0] or r1[0] is None: return False
    a,b=sorted([r1[1],r2[1]])
    return a=='kitchen' and b=='living'
walls={}
def addw(geom,t):
    if geom.is_empty: return
    segs=[]
    gs=getattr(geom,'geoms',[geom])
    for g in gs:
        if g.geom_type=='LineString' and g.length>0.01: segs.append(g)
        elif g.geom_type=='MultiLineString': segs+= [x for x in g.geoms if x.length>0.01]
    walls.setdefault(t,[]).extend(segs)
for i in range(len(rooms)):
    for j in range(i+1,len(rooms)):
        a,b=rooms[i],rooms[j]
        sh=a[2].boundary.intersection(b[2].boundary)
        if sh.is_empty or sh.length<0.01: continue
        if a[0]==b[0] and a[0] is not None: t=0.0 if isopen(a,b) else TP
        elif a[0] is None and b[0] is None: continue
        else: t=TD
        addw(sh,t)
    for core in (coreA,coreB):
        if rooms[i][0] is None: continue
        sh=rooms[i][2].boundary.intersection(core.boundary)
        addw(sh,TD)
W_out=[]
for t,segs in walls.items():
    m=linemerge(unary_union(segs)) if t>0 else MultiLineString(segs)
    for g in getattr(m,'geoms',[m]):
        W_out.append((list(g.coords),t))
W_out.append(([(14.77,14.265),(19.5,14.265)],0.2))
W_out.append(([(36.57,14.27),(41.38,14.27)],0.2))
W_out.append(([(41.795,10.69),(41.795,14.45)],0.83))
# doors local (unit A defs)
def doorsA0(e=X0E):
    return [((e,7.28),0.95,'entrance'),((4.4,5.6),0.9,'room'),((3.4,8.2),0.8,'room'),((3.9,10.0),0.8,'room'),
            ((4.9,10.0),0.8,'room'),((7.0,7.9),0.8,'room'),((7.0,5.6),0.8,'room')]
def doorsA1():
    return [((12.7,6.6),0.95,'entrance'),((12.0,4.2),0.8,'room'),((11.4,5.4),0.75,'room'),((13.4,4.2),0.8,'room'),((14.0,5.4),0.7,'room')]
def doorsA2(cb):
    return [((20.5,7.75),1.0,'entrance'),((22.0,cb),0.8,'room'),((22.55,6.6),0.8,'room'),((21.2,6.6),0.7,'room'),
            ((24.15,6.6),0.9,'room'),((25.0,9.9),0.8,'room'),((25.0,7.6),0.8,'room'),((24.15,11.0),0.8,'room')]
mp=lambda p:(56-p[0],p[1])
D=[]
D+=doorsA0()+doorsA1()+doorsA2(cbA)
D+=[(mp(p),w,k) for p,w,k in doorsA0()+doorsA1()+doorsA2(cbB)]
json.dump({'rooms':[(un,t,p.wkt) for un,t,p in rooms],'walls':W_out,'doors':D},open('local.json','w'))
# output
outj={'facade':FAC,'walls':[{'path':[glob(p) for p in c],'thickness':t} for c,t in W_out],'labels':[],'doors':[{'at':glob(p),'width':w,'kind':k} for p,w,k in D]}
import pickle; pickle.dump((rooms,outj),open('st.pkl','wb'))
