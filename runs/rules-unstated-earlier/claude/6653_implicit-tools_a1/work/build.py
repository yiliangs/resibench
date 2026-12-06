import json, math
from inp import *
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
F=0.35
W=[]  # (path_local, t)
def w(path,t=0.1): W.append((path,t))
L=[]  # (pt, type, unit)
def lab(p,t,u=None): L.append((p,t,u))
D=[]
def door(p,width,kind='room'): D.append((p,width,kind))

# ---- cores walls
w([(10.2,6.67),(14.73,6.67),(14.73,8.0)],0.2)        # unit0 vs stair (south/east)
w([(14.63,8.0),(19.1,8.0)],0.2)                        # unit0 vs corridor / unit1
w([(10.2,11.26),(16.3,11.26)],0.2)                     # unit1 vs stair & corridor
w([(16.3,8.0),(16.3,11.26)],0.2)                       # corridor vs unit1 kitchen
w([(10.5,11.45),(10.5,12.4),(11.41,12.4),(11.41,11.45),(10.5,11.45)],0.15)      # shaft
# ---- unit 0
w([(18.5,-1.0),(18.5,4.2)],0.3)                        # vs balcony
w([(10.4,-1.0),(14.6,-1.0)],0.1)                       # B1 | B2/hall
w([(14.6,-4.75),(14.6,0.8)],0.1)                       # B1,hall | living
w([(13.6,-1.0),(13.6,6.67)],0.1)                       # B2,B3 | hall
w([(10.0,2.7),(13.6,2.7)],0.1)                         # B2 | B3
w([(14.6,0.8),(15.6,0.8)],0.1)                         # hall | living
w([(15.6,0.8),(18.5,0.8)],0.0)                         # living | kitchen open
w([(15.6,0.8),(15.6,6.67)],0.1)                        # hall | kitchen, bath
w([(15.6,3.8),(18.45,3.8)],0.1)                        # kitchen | bath
w([(15.6,6.67),(19.0,6.67)],0.1)                       # bath | vestibule, WC
w([(16.3,6.67),(16.3,8.0)],0.1)                        # vestibule | WC
lab((12.2,-2.8),'bedroom',0); lab((11.8,0.8),'bedroom',0); lab((12.1,4.7),'bedroom',0)
lab((16.5,-2.0),'living',0); lab((17.0,2.3),'kitchen',0); lab((14.6,3.5),'corridor',0)
lab((17.0,5.2),'bathroom',0); lab((17.6,7.35),'bathroom',0); lab((20.3,1.6),'balcony',0)
door((15.3,8.0),1.0,'entrance')
door((14.1,-1.0),0.8); door((13.6,0.4),0.8); door((13.6,4.0),0.8)
door((15.1,0.8),0.9); door((15.6,5.2),0.8); door((16.3,7.35),0.8); door((18.5,0.0),0.9)
# ---- unit 1
w([(13.6,11.26),(13.6,18.83)],0.1)                     # west rooms | hall,living
w([(10.2,13.9),(13.6,13.9)],0.1)                       # bath | bedroom
w([(15.6,11.26),(15.6,15.0)],0.1)                      # hall | living
w([(13.6,15.0),(15.6,15.0)],0.1)                       # hall | living
w([(16.3,11.26),(18.4,11.26)],0.0)                     # kitchen open to living (overrides)
w([(10.2,18.83),(18.37,18.83)],0.3)                    # vs loggia
lab((12.4,12.9),'bathroom',1); lab((11.8,16.0),'bedroom',1); lab((14.6,13.0),'corridor',1)
lab((16.5,17.0),'living',1); lab((17.6,9.6),'kitchen',1); lab((14.0,20.0),'balcony',1)
door((15.1,11.26),0.95,'entrance')
door((13.6,12.6),0.8); door((13.6,14.5),0.8); door((15.6,13.5),0.9); door((16.0,18.83),0.9)
# ---- public corridor
lab((15.5,9.6),'corridor')

def G(p): return list(toG(p))
out={"facade":F,
 "walls":[{"path":[G(p) for p in path],"thickness":t} for path,t in W],
 "labels":[dict(at=G(p),type=t,**({"unit":u} if u is not None else {})) for p,t,u in L],
 "doors":[{"at":G(p),"width":wd,"kind":k} for p,wd,k in D]}
json.dump(out,open('layout.json','w'))
