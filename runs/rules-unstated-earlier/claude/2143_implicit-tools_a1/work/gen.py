import json, math
from rot import D, to_l, to_g
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
OUT_L = Polygon([to_l(p) for p in D['outline']])
F=0.3
def west(v):
    # u of west outline at v, + 0.15 (facade centre)
    ln=LineString([(0,v),(40,v)]).intersection(OUT_L)
    return round(ln.bounds[0]+0.15,2)
E=30.23
walls=[]; labels=[]; doors=[]
def W(path,t): walls.append((path,t))
def L(u,v,typ,unit=None): labels.append(((u,v),typ,unit))
def Dr(u,v,w,kind='room'): doors.append(((u,v),w,kind))

# mirror helper for unit 0 -> unit 3
M=6.5
def mv(v): return round(M-v,2)

# --- main demising walls
W([[west(12.42),12.42],[E,12.42]],0.3)          # unit0 south
W([[west(-5.92),-5.92],[E,-5.92]],0.3)          # unit3 north
W([[20.8,-5.92],[20.8,12.42]],0.25)             # W unit east
# lobby 2 strip north wall + corner
W([[20.8,-1.6],[26.4,-1.6],[26.4,-3.0]],0.25)
W([[26.4,-2.975],[E,-2.975]],0.15)              # bedroom vs stair2
# lobby 1 leg bottom
W([[20.8,3.11],[23.3,3.11]],0.32)
W([[23.085,7.5],[23.085,8.1],[26.4,8.1],[26.4,9.5]],0.25)
W([[26.4,9.485],[E,9.485]],0.15)                # kitchen vs stair1

# --- unit 0 (north) and unit 3 (mirror)
for unit,f in ((0,lambda v:v),(3,mv)):
    W([[22.7,f(12.42)],[22.7,f(15.0)]],0.12)
    W([[22.7,f(15.0)],[25.0,f(15.0)]],0.12)
    W([[20.8,f(16.6)],[25.0,f(16.6)]],0.12)
    W([[25.0,f(12.42)],[25.0,f(19.93)]],0.15)
    W([[20.8,f(12.42)],[20.8,f(19.93)]],0.15)
    W([[west(f(15.4)),f(15.4)],[20.8,f(15.4)]],0.12)
    W([[25.0,f(14.6)],[E,f(14.6)]],0)
    L(23.8,f(18.2),'bedroom',unit); L(18.5,f(13.9),'bedroom',unit); L(18.0,f(17.5),'bedroom',unit)
    L(23.85,f(13.7),'bathroom',unit); L(21.7,f(14.0),'corridor',unit)
    L(27.5,f(17.0),'living',unit); L(28.2,f(13.6),'kitchen',unit)
    Dr(21.75,f(12.42),1.0,'entrance')
    Dr(20.8,f(13.8),0.8); Dr(20.8,f(16.0),0.8); Dr(22.4,f(16.6),0.8); Dr(22.7,f(13.7),0.8); Dr(25.0,f(15.8),0.9)

# --- unit 1 (west strip)
W([[west(9.1),9.1],[20.8,9.1]],0.12)
W([[19.3,3.0],[19.3,9.1]],0.12)
W([[west(4.94),4.94],[19.3,4.94]],0.12)
W([[west(3.0),3.0],[20.8,3.0]],0.12)
W([[west(-3.2),-3.2],[20.8,-3.2]],0)
L(18.8,10.8,'bedroom',1); L(17.0,7.0,'bedroom',1); L(18.0,4.0,'bathroom',1)
L(20.0,6.0,'corridor',1); L(17.5,0.0,'living',1); L(18.7,-4.6,'kitchen',1)
Dr(20.8,6.5,1.0,'entrance'); Dr(20.05,9.1,0.8); Dr(19.3,7.5,0.8); Dr(19.3,4.0,0.7); Dr(20.05,3.0,0.9)

# --- unit 2 (east middle)
W([[20.8,0.0],[25.09,0.0]],0.12)     # bath/storeroom vs hall
W([[22.9,0.0],[22.9,3.11]],0.12)     # bath vs storeroom
W([[24.94,0.0],[24.94,1.05]],0.3)    # storeroom east under L-shaft
W([[26.4,-1.6],[26.4,4.4]],0.12)     # hall vs bedrooms
W([[26.4,1.0],[E,1.0]],0.12)         # bed1 vs bed2
W([[26.4,4.4],[E,4.4]],0.12)         # bed2 vs living
W([[24.94,3.0],[26.4,3.0]],0.12)     # hall column vs living nook
W([[E,7.0],[25.6,7.0],[25.6,8.1]],0)
L(23.5,-0.8,'corridor',2); L(21.85,1.5,'bathroom',2); L(23.85,1.0,'storeroom',2)
L(28.2,-1.0,'bedroom',2); L(28.2,2.7,'bedroom',2); L(27.5,5.7,'living',2); L(28.2,8.3,'kitchen',2)
Dr(23.5,-1.6,1.0,'entrance'); Dr(21.85,0.0,0.8); Dr(23.85,0.0,0.8); Dr(26.4,-0.8,0.8); Dr(26.4,2.0,0.8); Dr(25.75,3.0,0.9)

# public
L(21.8,10.5,'corridor'); L(21.7,-3.5,'corridor')

# --- shaft rings for shafts touching units
for co in D['cores']:
    if co['type']!='shaft': continue
    P=Polygon([to_l(p) for p in co['polygon']])
    c=P.centroid
    if 22.3<c.x<23.0 and (c.y>10 or c.y<-4): continue   # lobby shafts
    if 22.3<c.x<25 and -5.6<c.y<-5.3: continue
    R=P.buffer(0.05,join_style=2).exterior
    W([list(p) for p in R.coords],0.1)

def G(p): return list(to_g(p))
out={"facade":F,
 "walls":[{"path":[G(p) for p in path],"thickness":t} for path,t in walls],
 "labels":[dict(at=G(a),type=t,**({'unit':u} if u is not None else {})) for a,t,u in labels],
 "doors":[{"at":G(a),"width":w,"kind":k} for a,w,k in doors]}
json.dump(out,open('layout.json','w'))
