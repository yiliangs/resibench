import json, math, sys
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize
from geo import d, ang, tog
X0,Y0=14.35,-8.52
def G(p):  # local shifted -> global
    x,y=tog((p[0]+X0,p[1]+Y0)); return [round(x,2),round(y,2)]
walls=[]; labels=[]; doors=[]
def W(pts,t=0.12): walls.append((pts,t))
def L(x,y,typ,u=None): labels.append(((x,y),typ,u))
def D(x,y,w=0.8,kind='room'): doors.append(((x,y),w,kind))
DEM=0.25; P=0.12
# facade mid-band helpers (outer face - 0.15)
WX={'a':0.15,'b':1.48,'c':0.29,'d':1.5,'e':0.37}  # west mids
EX=11.8  # east mid
SY=1.28; NY=37.42
exec(open('plan.py').read())
out={"facade":0.3,
 "walls":[{"path":[G(p) for p in pts],"thickness":t} for pts,t in walls],
 "labels":[dict(at=G(a),type=t,**({"unit":u} if u is not None else {})) for a,t,u in labels],
 "doors":[{"at":G(a),"width":w,"kind":k} for a,w,k in doors]}
json.dump(out,open('layout.json','w'))
