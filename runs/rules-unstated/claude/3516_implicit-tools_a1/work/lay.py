import json, math
from ev import evaluate, A
WALLS=[];LABS=[];DOORS=[]
def w(*pts,t=0.12): WALLS.append(dict(path=[list(p) for p in pts],thickness=t))
def lab(x,y,ty,u=None):
    d=dict(at=[x,y],type=ty)
    if u is not None: d['unit']=u
    LABS.append(d)
def door(x,y,wd=0.8,kind='room'): DOORS.append(dict(at=[x,y],width=wd,kind=kind))
F=0.3
# facade centre lines (local)
XW,YN,YS,XE,YWN,YWS=6.47,13.24,-2.56,48.31,16.34,-5.67
XS=34.6; XN=33.9; X12=20.4
# ---------- public ----------
w((12.43,YS),(12.43,7.825),t=0.25)            # P1 lobby/U1
w((12.43,7.825),(19.025,7.825),t=0.25)        # P2
w((19.025,7.825),(19.025,6.77),t=0.25)        # P3
w((19.025,6.775),(47.83,6.775),t=0.2)           # P4
w((17.36,3.9),(47.83,3.9),t=0.25)             # P5
w((17.36,YS),(17.36,3.9),t=0.2)               # P6
w((12.43,-0.085),(14.49,-0.085),t=0.27)       # fillers around lift
w((14.49,-0.22),(14.49,1.85),t=0.24)
w((12.59,-0.085),(12.59,1.85),t=0.1)
# shaft wraps
w((47.82,6.12),(47.82,8.43),t=0.12); w((47.83,6.12),(XE,6.12),t=0.12); w((47.83,8.43),(XE,8.43),t=0.12)
w((47.82,2.24),(47.82,4.57),t=0.12); w((47.83,2.24),(XE,2.24),t=0.12); w((47.83,4.57),(XE,4.57),t=0.12)
lab(13.6,4.5,'corridor'); 
# party walls
w((XS,YS),(XS,3.9),t=0.3)
w((XN,6.77),(XN,YN),t=0.3)
w((X12,6.77),(X12,YN),t=0.3)
exec(open('units.py').read())
L=dict(facade=F,walls=WALLS,labels=LABS,doors=DOORS)
def tr(p):
    c,s=math.cos(math.radians(A)),math.sin(math.radians(A))
    return [round(p[0]*c-p[1]*s,2),round(p[0]*s+p[1]*c,2)]
G=dict(facade=F,walls=[dict(path=[tr(p) for p in x['path']],thickness=x['thickness']) for x in WALLS],
  labels=[dict(x,at=tr(x['at'])) for x in LABS],doors=[dict(x,at=tr(x['at'])) for x in DOORS])
json.dump(G,open('layout.json','w'))
evaluate(G,png='plan.png')
