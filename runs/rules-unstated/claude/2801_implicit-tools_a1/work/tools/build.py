import json,math,sys
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize
from shapely import affinity
d=json.load(open('/home/agent/work/input.json'))
th=math.atan2(-2.08,12.96)
AX=48.516
FAC=float(sys.argv[1]) if len(sys.argv)>1 else 0.4
TI=0.12; TL=0.2
TP=0.3
TC=0.3
walls=[]; labels=[]; doors=[]
def W(path,t): walls.append((path,t))
def L(at,typ,unit=None): labels.append((at,typ,unit))
def D(at,w,kind='room'): doors.append((at,w,kind))
E=14.5
WE=0.7
from shapely.geometry import LineString as _LS
OL=affinity.rotate(Polygon(d['outline']),-th,origin=(0,0),use_radians=True)
def fixend(path,t=0.0):
    # move endpoints at u==E/14.55/14.3/14.4/13.6 or WE to sit inside the facade band
    out=[list(p) for p in path]
    for i in (0,-1):
        p=out[i]
        if p[0]>=13.5 or p[0]<=WE+1e-9:
            cand=[]
            for dv in (-t/2-0.02,0,t/2+0.02):
                ln=_LS([(-5,p[1]+dv),(20,p[1]+dv)]).intersection(OL)
                xs=[c[0] for g in getattr(ln,'geoms',[ln]) for c in g.coords]
                cand.append(max(xs) if p[0]>=13.5 else min(xs))
            p[0]=round((min(cand)-FAC/2) if p[0]>=13.5 else (max(cand)+FAC/2),3)
    return out
# ---------- shared / corridor south half ----------
W([[7.6,11.96],[E,11.96]],TC)          # A: unit0 | corridor/stair
W([[7.6,11.96],[7.6,14.71]],TC)        # B: corridor west
W([[5.4,14.71],[14.55,14.71]],TC)      # C: corridor north / unit1
W([[WE,13.335],[7.6,13.335]],TP)       # D: party 0/1 (covers shaft)
W([[5.6,2.65],[7.71,2.65]],0.3)        # south shaft cover
L([8.5,13.3],'corridor')
D([8.55,11.96],1.0,'entrance'); D([8.55,14.71],1.0,'entrance')
# ---------- unit 0 ----------
u=0
W([[5.4,2.5],[5.4,13.335]],TL)
W([[WE,9.6],[5.4,9.6]],0)
W([[WE,4.6],[5.4,4.6]],0.25); L([3,3.5],'balcony',0); D([3.0,4.6],1.2)              # living|kitchen open
W([[5.4,5.8],[9.45,5.8]],TI)           # bedC | hall
W([[9.45,2.5],[9.45,11.96]],TL)
W([[9.45,6.8],[14.3,6.8]],TI)          # bedA|bedB
W([[9.45,10.1],[14.4,10.1]],TI)        # bedB|shower
W([[5.4,8.4],[7.6,8.4],[7.6,11.96]],TI)  # store/bath | hall
W([[5.4,10.4],[7.6,10.4]],0.1)         # store|bath
L([3,7],'living',u); L([3,11.5],'kitchen',u); L([7.4,4.2],'bedroom',u)
L([11.4,4.6],'bedroom',u); L([11.4,8.4],'bedroom',u); L([11.4,11.0],'bathroom',u)
L([6.5,9.4],'storeroom',u); L([6.5,12],'bathroom',u); L([7.4,7.1],'corridor',u)
D([5.4,7.1],0.9); D([7.4,5.8],0.8); D([9.45,6.3],0.8); D([9.45,7.4],0.8)
D([9.45,11.1],0.8); D([6.5,8.4],0.8); D([7.6,11.2],0.8)
# ---------- unit 1 ----------
u=1
W([[5.4,13.335],[5.4,21.0],[9.45,21.0]],TL)
W([[WE,16.9],[5.4,16.9]],TI)
W([[WE,22.0],[4.0,22.0],[4.0,24.258]],0.25); L([2.5,23.1],'balcony',1); D([2.5,22.0],1.2)
W([[5.4,17.0],[7.6,17.0],[7.6,21.0]],TI)
W([[5.4,19.65],[7.6,19.65]],0.1)
W([[9.45,14.71],[9.45,21.5],[13.6,21.5]],TL)
W([[9.45,21.5],[9.45,24.258]],0)
W([[9.45,18.3],[13.6,18.3]],TI)
L([3,15],'bedroom',u); L([3,20],'living',u); L([7.4,22.6],'living',u) if False else None
L([11.4,22.8],'kitchen',u); L([11.4,16.5],'bedroom',u); L([11.4,19.9],'bedroom',u)
L([6.5,14.1],'storeroom',u); L([6.5,18.4],'bathroom',u); L([6.5,20.33],"bathroom",u)
L([8.5,17.5],'corridor',u)
D([6.5,14.71],0.8); D([5.4,16.2],0.8); D([7.6,18.4],0.8); D([7.6,20.33],0.7)
D([9.45,15.6],0.8); D([9.45,19.6],0.8); D([8.5,21.0],0.9)
# ---------- central party wall ----------
CENTRAL=[([[WE,24.258],[E,24.258]],0.32),([[5.62,24.03],[7.70,24.03]],0.2)]
# mirror
def mv(p): return [p[0],round(AX-p[1],3)]
n=len(walls)
for path,t in list(walls):
    walls.append(([mv(p) for p in path],t))
for at,typ,un in list(labels):
    labels.append((mv(at),typ,None if un is None else 3-un))
for at,w,k in list(doors):
    doors.append((mv(at),w,k))
for path,t in CENTRAL:
    walls.append((path,t)); walls.append(([mv(p) for p in path],t))
walls=[(fixend(p,t),t) for p,t in walls]
# ---- transform to global
c,s=math.cos(th),math.sin(th)
def g(p): return [round(p[0]*c-p[1]*s,2), round(p[0]*s+p[1]*c,2)]
out={"facade":FAC,
 "walls":[{"path":[g(p) for p in path],"thickness":t} for path,t in walls],
 "labels":[dict(at=g(at),type=typ,**({} if un is None else {"unit":un})) for at,typ,un in labels],
 "doors":[{"at":g(at),"width":w,"kind":k} for at,w,k in doors]}
json.dump(out,open('/home/agent/work/layout.json','w'))
print("written",len(walls),"walls")
