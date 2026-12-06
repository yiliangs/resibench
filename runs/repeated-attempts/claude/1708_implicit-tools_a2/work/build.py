from inp import d
import math, json
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize
a=math.atan2(1.44,12.18); c,s=math.cos(a),math.sin(a); O=(3.31,0.0)
def inv(u,v): return [round(O[0]+u*c-v*s,2), round(O[1]+u*s+v*c,2)]
def fwd(p):
    x,y=p[0]-O[0],p[1]-O[1]; return (x*c+y*s, -x*s+y*c)
W=[]; L=[]; D=[]
def w(pts,t): W.append({"path":[inv(*p) for p in pts],"thickness":t})
def lab(u,v,t,unit=None):
    e={"at":inv(u,v),"type":t}
    if unit is not None: e["unit"]=unit
    L.append(e)
def door(u,v,wd,k="room"): D.append({"at":inv(u,v),"width":wd,"kind":k})
def wx(v):  # west facade centreline u
    if v<4.34: return 0.15
    if v<10.55: return -0.40
    if v<22.7: return -0.45
    return 0.03
E=12.08; S=0.15; N=26.85
# core-following demising wall (unit2 / stair)
def cu(v): return 7.27-0.06*(v-9.81)/5.68-0.13
# --- demising / core walls
w([(wx(8.75),8.75),(cu(8.75),8.75)],0.25)
w([(cu(8.75),8.75),(cu(17.0),17.0)],0.25)
w([(cu(9.66),9.66),(E,9.66)],0.2)
w([(wx(17),17.0),(E,17.0)],0.25)
# --- unit 0
w([(wx(4.5),4.5),(8.6,4.5)],0.12)
w([(8.6,4.5),(E,4.5)],0)
w([(4.0,S),(4.0,4.5)],0.12)
w([(6.9,S),(6.9,4.5)],0.12)
w([(3.0,4.5),(3.0,8.75)],0.12)
w([(3.0,5.8),(7.1,5.8)],0.12)
w([(5.3,5.8),(5.3,8.75)],0.1)
w([(7.1,5.8),(cu(8.75),8.75)],0.12)
w([(8.6,4.5),(8.6,9.66)],0.12)
lab(2.0,2.4,"bedroom",0); lab(5.45,2.4,"bedroom",0); lab(9.4,2.4,"living",0)
lab(10.3,7.0,"kitchen",0); lab(5.0,5.15,"corridor",0); lab(1.3,6.7,"bedroom",0)
lab(4.15,7.3,"bathroom",0); lab(6.2,7.3,"bathroom",0)
door(7.85,9.66,0.95,"entrance"); door(3.5,4.5,0.8); door(5.0,4.5,0.8); door(7.75,4.5,0.9)
door(3.0,5.15,0.8); door(4.15,5.8,0.8); door(6.2,5.8,0.7); door(8.6,7.5,0.8)
# --- unit 2
w([(3.8,13.6),(3.8,17.0)],0.12)
w([(wx(13.6),13.6),(4.9,13.6)],0.12)
w([(4.9,12.0),(4.9,14.2)],0.1)
w([(4.9,12.0),(7.1,12.0)],0.1)
w([(4.9,14.2),(7.1,14.2)],0.1)
w([(4.9,8.75),(4.9,12.0)],0)
w([(5.43,8.75),(5.43,10.01),(6.31,10.01),(6.31,8.75)],0.1)
lab(1.8,11.3,"living",2); lab(5.9,11.0,"kitchen",2); lab(1.6,15.3,"bedroom",2)
lab(5.9,13.1,"bathroom",2); lab(5.5,15.6,"corridor",2)
door(cu(16.2),16.2,0.95,"entrance"); door(3.8,15.4,0.8); door(4.35,13.6,0.8); door(6.0,14.2,0.8)
# --- unit 1
w([(3.7,17.0),(3.7,N)],0.12)
w([(wx(20.3),20.3),(3.7,20.3)],0.12)
w([(wx(23.5),23.5),(3.7,23.5)],0.12)
w([(5.0,18.6),(8.6,18.6)],0.12)
w([(8.6,17.0),(8.6,18.6)],0.12)
w([(5.0,18.6),(5.0,24.5)],0.12)
w([(3.7,24.5),(5.0,24.5)],0.12)
w([(5.0,21.0),(7.1,21.0)],0.1)
w([(7.1,18.6),(7.1,23.0)],0.12)
w([(5.0,23.0),(7.1,23.0)],0.12)
w([(7.1,20.0),(E,20.0)],0)
w([(7.1,23.0),(E,23.0)],0)
w([(5.43,23.0),(5.43,22.56),(6.19,22.56),(6.19,23.0)],0.1)
w([(9.2,N),(9.2,24.3),(E,24.3)],0.15)
lab(1.8,18.7,"bedroom",1); lab(1.8,21.9,"bedroom",1); lab(1.9,25.1,"bedroom",1)
lab(4.35,21.0,"corridor",1); lab(6.05,19.8,"bathroom",1); lab(6.6,22.0,"bathroom",1)
lab(10.3,18.8,"kitchen",1); lab(9.5,21.5,"dining",1); lab(7.0,25.3,"living",1)
lab(10.6,25.5,"balcony",1)
door(7.9,17.0,0.95,"entrance"); door(3.7,18.0,0.8); door(3.7,21.5,0.8); door(3.7,24.0,0.8)
door(5.0,19.8,0.8); door(5.0,21.9,0.7); door(5.0,23.75,0.9); door(8.6,17.85,0.8); door(9.2,25.5,0.9)
# corridor
lab(10.2,14.5,"corridor")
out={"facade":0.3,"walls":W,"labels":L,"doors":D}
json.dump(out,open('layout.json','w'))
