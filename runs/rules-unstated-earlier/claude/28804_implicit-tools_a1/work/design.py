import math, json
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
O=[[0.17, 5.82], [0.0, 5.88], [3.11, 14.27], [3.94, 16.52], [4.04, 16.48], [4.05, 16.51], [11.03, 13.92], [12.54, 13.36], [12.66, 13.7], [12.73, 13.88], [13.02, 14.65], [13.17, 15.08], [13.18, 15.08], [13.26, 15.3], [22.28, 11.96], [22.61, 11.84], [18.76, 1.46], [18.75, 1.46], [18.66, 1.21], [18.65, 1.19], [16.83, 1.86], [16.34, 2.04], [15.58, 0.0], [14.63, 0.35], [13.13, 0.91], [13.42, 1.71], [9.3, 3.24], [8.69, 1.6], [8.58, 1.28], [7.26, 1.77], [4.42, 2.82], [4.15, 2.92], [3.86, 2.13], [1.4, 3.04], [1.92, 4.44], [2.16, 5.08]]
C=[[9.49, 11.79], [11.79, 10.93], [10.22, 6.68], [7.91, 7.54]]
a=math.atan2(13.92-16.51,11.03-4.05)
ca,sa=math.cos(a),math.sin(a)
DX,DY=-2.05,3.34
def toL(p):
    x=p[0]*ca+p[1]*sa; y=-p[0]*sa+p[1]*ca
    return (x-DX,y-DY)
def toG(p):
    x=p[0]+DX; y=p[1]+DY
    return [round(x*ca-y*sa,2), round(x*sa+y*ca,2)]
F=0.45
outl=Polygon([toL(p) for p in O]); core=Polygon([toL(p) for p in C])
print("core local", [tuple(round(c,2) for c in p) for p in core.exterior.coords])
W=[]  # (path, t)
def w(path,t=0.15): W.append((path,t))
L=[]; D=[]
def lab(p,t,u=None): L.append((p,t,u))
def door(p,wd=0.8,k="room"): D.append((p,wd,k))
fc=0.22
# ---- core walls
CW=0.3
cx0,cx1,cy0,cy1=6.85,9.31,6.48,11.01
xw=cx0-0.14; xe=cx1+0.14; ys=cy0-0.14; yn=cy1+0.14
# unit boundary west of core (unit1 / core+landing), from landing south wall to core north
LS=4.3  # landing south wall
w([(xw,LS),(xw,yn)],CW)
w([(xw,yn),(xe,yn)],CW)
# unit0/unit1+landing boundary wall x=xe from south facade to north facade
w([(xe,2.93+fc+0.1),(xe,13.55+fc)],CW)  # check ends inside facade
w([(xw-0.1,LS),(xe,LS)],CW)
# ---- unit 1 (west)
X1=3.6; XH=5.2; YB=9.4; YH=8.0; YS=6.7
w([(fc,YB),(xw,YB)])            # bedrooms south wall
w([(X1,YB),(X1,13.55-fc)])       # between bedrooms
w([(fc,YS),(XH,YS)])            # living north wall
w([(2.5,YS),(2.5,YB)])           # bath east wall
w([(2.5,YH),(XH,YH)])            # storeroom north
w([(XH,LS+0.1),(XH,YH)])           # hall west wall
w([(XH,LS+0.1),(xw,LS+0.1)],0.12) # hall south wall
w([(XH,0.84),(XH,LS+0.1)],0)      # living / kitchen open
lab((1.8,11.5),"bedroom",1); lab((5,11.5),"bedroom",1)
lab((1.2,8),"bathroom",1); lab((3.8,7.3),"storeroom",1)
lab((4,8.7),"corridor",1); lab((2.5,4.5),"living",1); lab((7.5,2.5),"kitchen",1)
door((xw,5.4),1.0,"entrance"); door((3.0,YB)); door((4.6,YB)); door((2.5,8.7)); door((3.8,YH))
door((XH,5.6),0.9)
lab((8,5.4),"corridor")
# ---- unit 0 (east)
YN=11.4; YM=10.0; YK=7.4; XV=10.9
XB1,XB2=12.5,15.8
w([(xe,YN),(19.13-fc,YN)])
w([(XB1,YN),(XB1,15.62-fc)]); w([(XB2,YN),(XB2,15.62-fc)])
w([(XV,YM),(17.0,YM),(17.0,YN)])
w([(xe,4.4),(XV,4.4)])
w([(XV,4.4),(XV,YM)])
XK=13.6; XW=15.2
w([(XV,YK),(XW,YK),(XW,YM)])
w([(XK,YK),(XK,YM)])
w([(XK,2.93-fc),(XK,YK)],0)
lab((11,13.5),"bedroom",0); lab((14,13.5),"bedroom",0); lab((17.5,13.5),"bedroom",0)
lab((13,10.7),"corridor",0); lab((12.2,8.7),"bathroom",0); lab((14.4,8.7),"bathroom",0)
lab((12.2,5),"kitchen",0); lab((16.5,6),"living",0)
door((xe,5.4),1.0,"entrance"); door((11,YN)); door((14,YN)); door((16.45,YN)); door((16.2,YM)); door((12.2,YM)); door((14.4,YM))
door((XV,6.0),0.9)
# ---- build
band=outl.difference(outl.buffer(-F,join_style=2))
inner=outl.buffer(-F,join_style=2)
wb=unary_union([LineString(p).buffer(t/2,cap_style=2,join_style=2) for p,t in W if t>0])
free=inner.difference(wb).difference(core)
# zero walls split
from shapely.ops import split
pieces=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
for p,t in W:
    if t==0:
        ln=LineString(p); new=[]
        for g in pieces:
            r=split(g,ln); new+=list(r.geoms)
        pieces=new
tot={}
for g in pieces:
    ls=[l for l in L if g.contains(Point(l[0]))]
    if g.area<0.05: continue
    print(round(g.area,2), ls if ls else "UNLABELED", [round(c,1) for c in g.centroid.coords[0]])
    if len(ls)>1: print("  MULTI LABEL!")
    if ls: tot[ls[0][2]]=tot.get(ls[0][2],0)+g.area
print(tot)
for p,wd,k in D:
    if not any(LineString(pp).buffer(t/2+0.01).contains(Point(p)) for pp,t in W):
        print("door not in wall",p)
out={"facade":F,
 "walls":[{"path":[toG(q) for q in p],"thickness":t} for p,t in W],
 "labels":[dict(at=toG(p),type=t,**({"unit":u} if u is not None else {})) for p,t,u in L],
 "doors":[{"at":toG(p),"width":wd,"kind":k} for p,wd,k in D]}
json.dump(out,open("layout.json","w"))
import pickle; pickle.dump((outl,core,W,L,D,pieces),open("st.pkl","wb"))
