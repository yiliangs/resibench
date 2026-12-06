import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
d=json.load(open('/home/agent/work/input.json'))
ang=math.atan2(27.74,23.24); c,s=math.cos(ang),math.sin(ang)
def tl(p): x,y=p; return (x*c+y*s-5.9, -x*s+y*c+8.65)
def tw(p):
    U,V=p; u=U+5.9; v=V-8.65
    return [round(u*c-v*s,2), round(u*s+v*c,2)]
F=0.27
walls=[]; labels=[]; doors=[]
def W(pts,t=0.12): walls.append((pts,t))
def L(p,typ,unit=None): labels.append((p,typ,unit))
def D(p,w=0.8,kind='room'): doors.append((p,w,kind))
def ring(b):
    u0,v0,u1,v1=b; o=0.07
    W([(u0-o,v0-o),(u1+o,v0-o),(u1+o,v1+o),(u0-o,v1+o),(u0-o,v0-o)],0.12)
    return (u0-o,v0-o,u1+o,v1+o)
# shafts bboxes local
shafts={}
for co in d['cores']:
    if co['type']=='shaft':
        P=Polygon([tl(p) for p in co['polygon']]); b=P.bounds
        shafts[round(b[0])]=b
S=0.15; N=14.82
# demising
W1,W2,W3,W4,W5=8.87,16.13,23.3,30.39,37.6
for u in (W1,W2,W4,W5): W([(u,S),(u,N)],0.25)
W([(W3,S),(W3,N)],0.3)
# landings
LW=6.2
L((12.5,4.8),'corridor'); L((34.0,4.8),'corridor')
UW,UN1,UA,UB,UN2,UE=5,1,2,3,4,0
# ---- West unit (unit 5)
r=ring(shafts[7])  # (6.85,5.78,7.27,8.35)
W([(5.6,S),(5.6,3.5)],0)            # kitchen/living open
W([(5.6,3.5),(W1,3.5)])             # kitchen/hall
W([(5.6,3.5),(5.6,r[1])])           # hall/living
W([(4.6,r[1]),(r[0],r[1])])         # bath south
W([(4.6,r[1]),(4.6,9.6)])           # bath west / living-corridor
W([(4.6,r[3]),(r[0],r[3])])         # bath north
W([(1.72,9.6),(W1,9.6)])            # north row
W([(5.8,9.6),(5.8,N)])              # bedroom split
W([(1.49,4.4),(2.3,4.4),(2.3,8.45),(1.72,8.45)],0.15)  # loggia
L((7.2,1.8),'kitchen',UW); L((3.5,2.5),'living',UW); L((7.2,4.6),'corridor',UW)
L((5.7,7.0),'bathroom',UW); L((3.8,12),'bedroom',UW); L((7.3,12),'bedroom',UW)
L((1.2,6.4),'balcony',UW)
D((W1,4.6),1.0,'entrance'); D((5.6,4.6),0.9); D((7.6,3.5),0.8); D((5.7,r[3]),0.8)
D((5.2,9.6),0.8); D((7.9,9.6),0.8); D((2.3,6.4),0.9)
# ---- N1 & N2 (2.5)
def north(off,shaftkey,unit):
    r=ring(shafts[shaftkey])
    x=lambda u:u+off
    W([(r[2],LW),(x(W2),LW)],0.2)
    W([(x(11.3),LW),(x(11.3),8.8)]); W([(x(14.3),LW),(x(14.3),8.8)])
    W([(x(W1),8.8),(x(11.3),8.8)]); W([(x(11.3),8.8),(x(13.2),8.8)],0); W([(x(13.2),8.8),(x(W2),8.8)])
    W([(x(13.2),8.8),(x(13.2),N)]); W([(x(W1),10.4),(x(13.2),10.4)],0)
    L((x(10.3),7.5),'bathroom',unit); L((x(12.8),7.5),'corridor',unit); L((x(15.2),7.5),'storeroom',unit)
    L((x(11.0),9.6),'kitchen',unit); L((x(11.0),12.5),'living',unit); L((x(14.6),12),'bedroom',unit)
    D((x(12.3),LW),1.0,'entrance'); D((x(11.3),7.5)); D((x(14.3),7.5)); D((x(13.75),8.8))
north(0,9,UN1); north(21.52,31,UN2)
# ---- A-type (entrance west): A and E
def atype(w0,w1,shaftkey,unit,split=19.3,hall2=20.4):
    r=ring(shafts[shaftkey])
    W([(w0,4.1),(split,4.1)]); W([(split,S),(split,r[1])])
    W([(w0,r[1]),(r[0],r[1])]); W([(split,r[1]),(hall2,r[1])]); W([(hall2,r[1]),(w1,r[1])],0)
    W([(r[0],r[1]),(r[0],9.6)]); W([(hall2,r[1]),(hall2,9.6)])
    W([(w0,9.6),(w1,9.6)]); W([(split,9.6),(split,N)])
    a=w0+0.125
    L(((a+split)/2,2.2),'bedroom',unit); L(((split+w1)/2,2.8),'living',unit)
    L(((a+split)/2,4.95),'corridor',unit); L(((a+r[0])/2,7.7),'bathroom',unit)
    L(((hall2+w1)/2,7.7),'kitchen',unit)
    L(((a+split)/2,12.0),'bedroom',unit); L(((split+w1)/2,12.0),'bedroom',unit)
    D((w0,4.95),1.0,'entrance'); D(((a+split)/2,4.1)); D((split,4.95),0.9); D(((a+r[0])/2,r[1]))
    D((hall2,7.7)); 
    h0=r[2]+0.06; D(((h0+split-0.06)/2,9.6)); D(((split+0.06+hall2-0.06)/2,9.6))
atype(W2,W3,18,UA)
atype(W5,44.82,40,UE,split=40.8,hall2=41.8)
W([(44.82,4.3),(44.82,8.5)],0.3); L((45.5,6.4),'balcony',UE); D((44.82,5.1),0.9)
# ---- B
r=ring(shafts[25])
W([(W3,4.1),(W4,4.1)]); W([(26.8,S),(26.8,4.1)])
W([(r[0],4.1),(r[0],8.4)])
W([(r[2],r[1]),(28.6,r[1])]); W([(28.6,r[1]),(28.6,8.4)])
W([(W3,8.4),(r[2],8.4)]); W([(r[2],8.4),(27.4,8.4)],0); W([(27.4,8.4),(28.6,8.4)])
W([(27.4,8.4),(27.4,N)]); W([(27.4,9.6),(W4,9.6)])
L((25.1,2.2),'bedroom',UB); L((28.5,2.2),'bedroom',UB); L((24.2,6.3),'bathroom',UB)
L((27.5,4.9),'corridor',UB); L((27.0,7.0),'kitchen',UB); L((25.4,11.5),'living',UB); L((28.8,12),'bedroom',UB)
D((W4,4.95),1.0,'entrance'); D((26.0,4.1)); D((28.5,4.1)); D((r[0],4.95)); D((27.0,r[1])); D((27.4,9.0)); D((29.4,9.6))
out={"facade":F,
 "walls":[{"path":[tw(p) for p in pts],"thickness":t} for pts,t in walls],
 "labels":[dict(at=tw(p),type=ty,**({"unit":u} if u is not None else {})) for p,ty,u in labels],
 "doors":[{"at":tw(p),"width":w,"kind":k} for p,w,k in doors]}
json.dump(out,open('/home/agent/work/layout.json','w'))
print(len(walls),len(labels),len(doors))
