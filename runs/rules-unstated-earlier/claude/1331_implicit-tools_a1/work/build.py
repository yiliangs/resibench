import json,math
exec(open('geo.py').read().split("A=math")[0])
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union,polygonize,split
A=math.degrees(math.atan2(5.93+5.31,6.19+5.53))
def rot(p,a):
    r=math.radians(a);c,s=math.cos(r),math.sin(r);x,y=p
    return [round(x*c-y*s,2),round(x*s+y*c,2)]
W=[]
def w(path,t): W.append((path,t))
# demising
w([[15.08,6.0],[15.08,-3.2],[15.6,-3.2],[15.6,-6.25]],0.25)
w([[17.985,5.45],[17.985,-0.3],[18.3,-0.3],[18.3,-3.2],[17.7,-3.2],[17.7,-6.25]],0.25)
# left unit 1
w([[6.0,1.7],[15.08,1.7]],0.12)
w([[9.2,1.7],[9.2,6.0]],0.12)
w([[12.33,1.7],[12.33,6.0]],0.3)
w([[6.0,0.3],[13.0,0.3]],0.12)
w([[6.0,-1.5],[15.08,-1.5]],0.12)
w([[13.0,-1.5],[13.0,0.3]],0.12)
w([[9.3,-1.5],[9.3,0.3]],0.12)
w([[11.3,-1.5],[11.3,0.3]],0.12)
w([[12.4,-7.2],[12.4,-3.0],[15.08,-3.0]],0)
# right unit 0
w([[17.985,2.3],[27.55,2.3]],0.3)
w([[22.0,2.3],[22.0,5.5]],0.12)
w([[19.9,-2.3],[19.9,0.8]],0.12)
w([[19.9,0.8],[23.7,0.8]],0.12)
w([[22.4,-2.3],[22.4,0.8]],0.12)
w([[23.7,-2.3],[23.7,2.3]],0.12)
w([[18.3,-2.3],[23.7,-2.3]],0.12)
w([[23.7,-2.3],[26.6,-2.3]],0)
L=[]
def l(at,t,u=None):
    d={"at":at,"type":t}
    if u is not None: d["unit"]=u
    L.append(d)
l([7.7,3.8],"bedroom",1);l([10.8,3.8],"bedroom",1);l([13.7,3.8],"bedroom",1)
l([9.0,1.0],"corridor",1);
l([7.7,-0.6],"bathroom",1);l([10.3,-0.6],"bathroom",1);l([12.1,-0.6],"storeroom",1)
l([9.0,-3.5],"living",1);l([13.7,-4.8],"kitchen",1)
l([20.0,3.8],"bedroom",0);l([24.2,3.8],"bedroom",0)
l([19.1,0.0],"corridor",0)
l([21.1,-0.7],"bathroom",0);l([23.05,-0.7],"storeroom",0);l([25.0,0.0],"kitchen",0)
l([22.0,-4.2],"living",0)
l([16.6,-2.0],"corridor")
D=[]
def d(at,wd,k="room"): D.append({"at":at,"width":wd,"kind":k})
d([15.08,-0.85],1.0,"entrance");d([18.3,-1.2],1.0,"entrance")
d([8.4,1.7],0.8);d([10.5,1.7],0.8);d([13.6,1.7],0.8)
d([7.7,0.3],0.8);d([10.3,0.3],0.7);d([12.1,0.3],0.7);d([14.0,-1.5],0.9)
d([19.2,2.3],0.8);d([23.0,2.3],0.8);d([21.0,0.8],0.8);d([23.05,0.8],0.7);d([23.7,1.55],0.8);d([19.15,-2.3],0.9)
out={"facade":0.3,
 "walls":[{"path":[rot(p,A) for p in path],"thickness":t} for path,t in W],
 "labels":[{**x,"at":rot(x["at"],A)} for x in L],
 "doors":[{**x,"at":rot(x["at"],A)} for x in D]}
json.dump(out,open('layout.json','w'))
