import json,math,sys
import numpy as np
from shapely.geometry import Polygon,LineString,Point,MultiPolygon
from shapely.ops import unary_union,polygonize
import shapely
sys.path.insert(0,'/home/agent/work/tools')
from png import write_png
d=json.load(open('/home/agent/work/inp.json'))
A=math.atan2(8.9,10.61); C,S=math.cos(A),math.sin(A)
def G(p):  # local -> global
    x,y=p; return [round(x*C-y*S,2), round(x*S+y*C,2)]
def L(p):
    x,y=p; return (x*C+y*S, -x*S+y*C)
P=dict(yS1=-4.9, xcol=20.7, yMwB=0.48)
for a in sys.argv[1:]:
    k,v=a.split('='); P[k]=float(v)
walls=[]; labels=[]; doors=[]
def W(path,t): walls.append((path,t))
def Lb(at,ty,u=None): labels.append((at,ty,u))
def Dr(at,w=0.8,kind='room'): doors.append((at,w,kind))
TD=0.25; TI=0.12
yS1=P['yS1']; yN1=5.92-yS1; xc=P['xcol']
# ---------- South unit S (unit 1) ----------
def south(m):  # m: mirror function on y
    f=lambda pts:[(x,m(y)) for x,y in pts]
    return f
mS=lambda y:y
mN=lambda y:5.92-y
def endunit(m,unit,north):
    f=lambda pts:[(x,m(y)) for x,y in pts]
    # demising/core walls
    W(f([(22.5,-7.25),(30.3,-7.25)]),TD)          # W3
    W(f([(22.5,-3.6),(22.5,-7.25)]),0.2)           # W2
    xe = 23.08 if north else 22.96
    W(f([(xc,-3.6),(xe,-3.6)]),TD)                 # W1 corridor/unit
    W(f([(xe,-3.6),(xe,-3.95 if north else -3.87)]),0.1)               # cap to elevator
    W(f([(16.6,yS1),(xc,yS1)]),TD)                 # unit/Mw
    W(f([(24.84 if not north else 24.87,-3.95),(25.19 if not north else 25.22,-3.95)]),0.1)  # plug
    # interior
    W(f([(xc,yS1),(xc,-13.7)]),TI)                 # column wall
    yb13=-7.8 if north else -7.75; yb12=-10.71
    if north: yb12=5.92-16.74
    W(f([(16.6,yb13),(xc,yb13)]),TI)
    W(f([(14.6,yb12),(xc,yb12)]),TI)
    W(f([(22.5,-7.25),(22.5,-11.8)]),TI)           # hall east wall
    W(f([(xc,-11.8),(24.65,-11.8)]),TI)            # hall/bath2 bottom
    W(f([(24.65,-7.25),(24.65,-11.8)]),TI)         # baths east
    W(f([(22.5,-9.5),(24.65,-9.5)]),TI)            # bath1/bath2
    W(f([(24.65,-9.5),(30.3,-9.5)]),0)             # kitchen/living open
    Lb(f([(18.6,(yS1+yb13)/2)])[0],'bedroom',unit)
    Lb(f([(18.6,(yb13+yb12)/2)])[0],'bedroom',unit)
    Lb(f([(18.6,-12.2)])[0],'bedroom',unit)
    Lb(f([(21.6,-6.0)])[0],'corridor',unit)
    Lb(f([(23.6,-8.4)])[0],'bathroom',unit)
    Lb(f([(23.6,-10.6)])[0],'bathroom',unit)
    Lb(f([(27.5,-8.4)])[0],'kitchen',unit)
    Lb(f([(27.0,-11.5)])[0],'living',unit)
    Dr(f([(21.65,-3.6)])[0],1.0,'entrance')
    Dr(f([(xc,(yS1+yb13)/2)])[0])
    Dr(f([(xc,yb13-0.6)])[0])
    Dr(f([(xc,-11.33 if north else -11.28)])[0])
    Dr(f([(22.5,-8.4)])[0])
    Dr(f([(22.5,-10.6)])[0])
    Dr(f([(21.6,-11.8)])[0],0.9)
endunit(mS,1,False)
endunit(mN,2,True)
# ---------- corridors ----------
for m in (mS,mN):
    f=lambda pts:[(x,m(y)) for x,y in pts]
    W(f([(xc,yS1),(xc,-1.7)]),TD)        # Wc1
    W(f([(xc,-1.7),(27.0,-1.7)]),TD)      # W4
    W(f([(27.0,-1.7),(27.0,-3.33)]),TD)   # Wc2
    W(f([(26.9,-3.28),(30.3,-3.28)]),0.14)  # Ws (unit/stair)
    Lb(f([(24.0,-2.6)])[0],'corridor')
# ---------- Me (unit 0) east-middle ----------
yMB=P['yMwB']
W([(20.7,yMB),(22.88,yMB)],TD)            # Mw/Me
W([(22.88,yMB),(22.88,7.62)],TD)          # Mw/Me along X1
W([(22.88,-1.7),(22.88,yMB)],TI)          # Me bath / hall
W([(27.0,-1.7),(27.0,3.95)],TI)           # bedrooms west wall
W([(27.0,3.95),(27.0,7.62)],0)            # living open
W([(27.0,-0.2),(30.3,-0.2)],TI)           # R1/R2
W([(27.0,3.95),(30.3,3.95)],TI)           # R2/R3
W([(22.88,0.3),(24.77,0.3)],TI)           # store south
W([(24.77,0.3),(24.77,0.7)],TI)           # store east stub to X2 ring
W([(22.88,2.8),(27.0,2.8)],0)             # hall/dining
W([(23.3,5.3),(27.03,5.3)],0)              # dining/kitchen
Lb((21.8,-0.6),'bathroom',0)
Lb((25.5,-0.7),'corridor',0)
Lb((23.9,1.4),'storeroom',0)
Lb((25.0,4.0),'dining',0)
Lb((25.0,6.4),'kitchen',0)
Lb((28.6,6.5),'living',0)
Lb((28.6,-1.7),'bedroom',0)
Lb((28.6,1.8),'bedroom',0)
Dr((25.9,-1.7),1.0,'entrance')
Dr((22.88,-0.6))
Dr((23.85,0.3))
Dr((27.0,-0.9))
Dr((27.0,1.0))
# ---------- Mw (unit 3) west-middle ----------
yL=P.get('yL',3.6); yBa=P.get('yBa',6.2); yBt=P.get('yBt',2.5)
W([(xc,-1.7),(xc,yMB)],TD)
W([(xc,yMB),(xc,yN1)],TI)
W([(16.6,-1.85),(xc,-1.85)],0)              # kitchen/living open
W([(16.6,yL),(xc,yL)],TI)
W([(14.6,yBa),(xc,yBa)],TI)
W([(xc,yBt),(22.88,yBt)],TI)              # bath/hall
Lb((18.6,-3.2),'kitchen',3)
Lb((18.6,0.5),'living',3)
Lb((18.6,(yL+yBa)/2),'bedroom',3)
Lb((18.6,(yBa+yN1)/2),'bedroom',3)
Lb((21.8,(yMB+yBt)/2),'bathroom',3)
Lb((21.8,5.0),'corridor',3)
Dr((21.8,7.62),1.0,'entrance')
Dr((21.8,yBt))
Dr((xc,(yBt+yL)/2),0.9)
Dr((xc,(yL+yBa)/2))
Dr((xc,yBa+0.55))
# ---------- shaft rings for X1, X2 ----------
cores=[]
for k in d['cores']:
    pg=k['polygon']; ex=pg['exterior'] if isinstance(pg,dict) else pg
    cores.append((k['type'],Polygon(ex)))
rings=[]
for ty,pg in cores:
    lp=Polygon([L(p) for p in pg.exterior.coords])
    c=lp.centroid
    if ty=='shaft' and -1<c.y<8:
        r=lp.buffer(0.055,join_style=2)
        rings.append(list(r.exterior.coords))
for r in rings: W([(x,y) for x,y in r],0.1)
out={"facade":0.3,"walls":[],"labels":[],"doors":[]}
for path,t in walls: out['walls'].append({"path":[G(p) for p in path],"thickness":t})
for at,ty,u in labels:
    o={"at":G(at),"type":ty}
    if u is not None: o['unit']=u
    out['labels'].append(o)
for at,w,k in doors: out['doors'].append({"at":G(at),"width":w,"kind":k})
json.dump(out,open('/home/agent/work/layout.json','w'))
print('walls',len(walls),'labels',len(labels),'doors',len(doors))
