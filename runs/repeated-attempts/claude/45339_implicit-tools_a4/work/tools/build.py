import math, json, sys
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
sys.path.insert(0,'.')
exec(open('rot.py').read().split('for i in')[0])
th=math.radians(21.5); c,s=math.cos(th),math.sin(th)
def G(p):
    u,v=p; return [round(u*c-v*s,2), round(u*s+v*c,2)]
F=0.45
W=[]  # (path local, t)
def w(path,t): W.append((path,t))
# demising / core
w([[8.3,4.82],[20.6,4.82]],0.3)          # south demising
w([[9.8,7.62],[17.5,7.62]],0.3)          # north demising
w([[17.5,4.82],[17.5,7.62]],0.3)         # landing east
w([[10.0,4.82],[10.0,7.62]],0.1)          # core west sliver
# unit 1
w([[12.4,7.62],[12.4,16.2]],0.2)
w([[8.3,10.2],[12.4,10.2]],0)
w([[12.4,10.2],[16.1,10.2]],0.12)
w([[12.4,11.5],[16.1,11.5]],0.12)
w([[14.6,7.62],[14.6,10.2]],0.1)
w([[16.1,7.62],[16.1,10.2]],0.12)
w([[16.1,11.5],[16.1,16.2]],0.12)
w([[16.1,13.2],[17.5,13.2]],0.12)
w([[17.5,7.62],[17.5,16.2]],0.2)
w([[17.5,8.8],[21.8,8.8]],0.15)
w([[17.5,12.0],[21.8,12.0]],0.15)
# unit 0
w([[8.3,3.4],[15.4,3.4]],0.12)
w([[16.6,3.4],[17.9,3.4]],0.1)
w([[8.5,2.9],[8.5,1.0],[12.0,1.0]],0)
w([[12.0,-1.7],[12.0,3.4]],0.2)
w([[10.0,3.4],[10.0,4.82]],0.1)
w([[15.4,-1.7],[15.4,3.4]],0.2)
w([[15.4,1.6],[20.55,1.6]],0.12)
w([[16.6,1.6],[16.6,3.4]],0.1)
w([[17.9,1.6],[17.9,4.82]],0.12)
L=[]
def lab(p,t,u=None): L.append((p,t,u))
lab([13.6,6.2],'corridor')
# unit 1
lab([10.5,13.5],'living',1); lab([10.4,8.9],'kitchen',1); lab([13.5,8.9],'bathroom',1); lab([15.35,8.9],'bathroom',1)
lab([14.2,13.8],'bedroom',1); lab([16.8,14.6],'storeroom',1); lab([14.8,10.85],'corridor',1)
lab([19.6,6.8],'bedroom',1); lab([19.6,10.4],'bedroom',1); lab([19.6,14.0],'bedroom',1)
# unit 0
lab([6.5,0.2],'living',0); lab([10.3,2.2],'kitchen',0); lab([9.25,4.06],'storeroom',0); lab([13.0,4.06],'corridor',0)
lab([13.7,0.9],'bedroom',0); lab([17.9,0.0],'bedroom',0); lab([17.25,2.5],'bathroom',0); lab([19.1,3.2],'bathroom',0)
D=[]
def door(p,wd,k='room'): D.append((p,wd,k))
door([14.8,4.82],1.0,'entrance'); door([16.8,7.62],1.0,'entrance')
door([12.4,10.85],0.9); door([13.5,10.2],0.8); door([15.35,10.2],0.7); door([13.5,11.5],0.8); door([16.8,13.2],0.7)
door([17.5,8.25],0.8); door([17.5,10.85],0.8); door([17.5,12.6],0.8)
door([10.0,4.06],0.7); door([11.0,3.4],0.9); door([13.7,3.4],0.8); door([16.0,1.6],0.8); door([16.6,2.5],0.7); door([17.9,4.06],0.8)
out={"facade":F,"walls":[{"path":[G(p) for p in path],"thickness":t} for path,t in W],
     "labels":[dict({"at":G(p),"type":t},**({"unit":u} if u is not None else {})) for p,t,u in L],
     "doors":[{"at":G(p),"width":wd,"kind":k} for p,wd,k in D]}
json.dump(out,open('layout.json','w'))
