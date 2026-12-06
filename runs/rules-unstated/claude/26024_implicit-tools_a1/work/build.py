import json,math
exec(open('geo.py').read().split("for name")[0])
from shapely.geometry import LineString, Point, box
from shapely.ops import unary_union
th=math.radians(58.8); c,s=math.cos(th),math.sin(th)
def back(p): u,v=p; return [round(u*c-v*s,2), round(u*s+v*c,2)]
F=0.4
W=[]; L=[]; D=[]
def w(path,t): W.append((path,t))
def lab(p,typ,unit=None): L.append((p,typ,unit))
def door(p,wd,kind='room'): D.append((p,wd,kind))
# ---- core surrounds
w([(18.04,0.0),(22.0,0.0),(22.0,-3.56),(17.765,-3.56)],0.25)    # stair N,E,S
w([(14.055,-1.14),(14.055,-2.965),(17.765,-2.965),(17.765,-3.56)],0.25) # strip W end + S + shaft side
w([(14.055,-1.385),(17.85,-1.385),(18.04,0.0)],0.25)  # strip N + slanted
# party walls
w([(18.04,0.0),(18.04,2.95)],0.3)   # A|C
w([(17.9,-3.56),(17.9,-6.95)],0.3)  # B|D
w([(22.0,-1.78),(26.5,-1.78)],0.25) # A|B
w([(5.5,-2.55),(14.055,-2.55)],0.25)  # C|D and C bed2/hall
w([(8.6,-2.55),(8.6,-6.8)],0.25)      # C|D
# ---- unit A (and mirrored B)
def AB(unit,m):
    M=(lambda p:(p[0],p[1])) if not m else (lambda p:(p[0],-3.56-p[1]))
    P=lambda pts:[M(p) for p in pts]
    w(P([(18.04,2.75),(20.5,2.75)]),0.12)
    w(P([(20.5,0.0),(20.5,5.8)]),0.12)
    w(P([(18.0,5.8),(20.5,5.8)]),0.0)
    w(P([(20.5,5.8),(23.9,5.8)]),0.12)
    w(P([(22.0,0.0),(22.0,4.6)]),0.12)
    w(P([(22.0,1.5),(26.5,1.5)]),0.12)
    w(P([(22.0,4.6),(26.5,4.6)]),0.12)
    w(P([(23.9,4.6),(23.9,9.18)]),0.12)
    lab(M((19.3,1.4)),'bathroom',unit)
    lab(M((19.3,4.2)),'kitchen',unit)
    lab(M((20.5,7.4)),'living',unit)
    lab(M((21.2,3.0)),'corridor',unit)
    lab(M((24.0,0.0)),'bedroom',unit)
    lab(M((24.0,3.0)),'bedroom',unit)
    lab(M((25.3,7.0)),'bedroom',unit)
    door(M((21.25,0.0)),1.0,'entrance')
    door(M((20.5,1.4)),0.8); door(M((20.5,4.3)),0.8)
    door(M((21.25,5.8)),0.9)
    door(M((22.0,0.8)),0.8); door(M((22.0,3.0)),0.8)
    door(M((23.9,5.2)),0.8)
AB(2,False); AB(3,True)
# ---- unit C (index 2? decide)
CU=1; DU=0
w([(5.62,-1.14),(14.055,-1.14)],0.12)   # hall north
w([(9.4,-1.14),(9.4,3.36)],0.12)       # bed1 east
w([(11.9,-1.14),(11.9,0.9),(14.6,0.9),(14.6,-1.385)],0.12)  # bath
w([(14.6,0.9),(14.6,3.4)],0.0)         # living|kitchen open
lab((7.5,1.0),'bedroom',CU); lab((7.0,-5.0),'bedroom',CU)
lab((10.0,-1.8),'corridor',CU); lab((12.0,2.0),'living',CU)
lab((13.2,-0.3),'bathroom',CU); lab((16.2,0.8),'kitchen',CU)
door((14.055,-1.81),0.95,'entrance')
door((8.4,-1.14),0.8); door((10.6,-1.14),0.9); door((13.0,-1.14),0.8); door((7.3,-2.55),0.8)
# ---- unit D
w([(12.9,-2.55),(12.9,-6.8)],0.0)
w([(15.4,-2.965),(15.4,-6.8)],0.12)
w([(15.4,-4.4),(17.9,-4.4)],0.12)
lab((10.8,-4.6),'living',DU); lab((14.1,-4.8),'kitchen',DU)
lab((16.6,-3.75),'corridor',DU); lab((16.6,-5.5),'bathroom',DU)
door((16.5,-2.965),1.0,'entrance'); door((15.4,-3.75),0.8); door((16.6,-4.4),0.8)

out={"facade":F,
 "walls":[{"path":[back(p) for p in path],"thickness":t} for path,t in W],
 "labels":[dict(at=back(p),type=ty,**({} if u is None else {"unit":u})) for p,ty,u in L],
 "doors":[{"at":back(p),"width":wd,"kind":k} for p,wd,k in D]}
json.dump(out,open('layout.json','w'))
