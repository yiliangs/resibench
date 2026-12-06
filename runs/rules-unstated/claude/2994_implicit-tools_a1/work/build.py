import json,math
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union,polygonize
d=json.load(open('in.json'))
a=math.atan2(6.74-5.66,16.29-13.95); ca,sa=math.cos(a),math.sin(a); O=(3.58,0.0)
def G(p): u,v=p; return (round(O[0]+u*ca-v*sa,2),round(O[1]+u*sa+v*ca,2))
def L(p): x,y=p[0]-O[0],p[1]-O[1]; return (x*ca+y*sa,-x*sa+y*ca)
F=0.4
outline=Polygon(d['outline'])
clipper=outline.buffer(-F/2,join_style=2)
walls=[]
def W(pts,t,clip=True):
    g=[G(p) for p in pts]
    ls=LineString(g)
    if clip:
        ls=ls.intersection(clipper)
        g=[(round(x,2),round(y,2)) for x,y in ls.coords]
    walls.append({"path":[list(p) for p in g],"thickness":t})
# core rings
for c in d['cores']:
    P=Polygon(c['polygon'])
    t=0.25 if c['type']=='staircase' else 0.1
    r=P.buffer(t/2,join_style=2).simplify(0.01)
    pts=[(round(x,2),round(y,2)) for x,y in r.exterior.coords]
    walls.append({"path":[list(p) for p in pts],"thickness":t})
BIG=-5; TOP=15
# west unit
WX=11.65
W([(BIG,4.4),(4.4,4.4)],0.3)
W([(4.4,4.4),(WX,4.4)],0.15)
W([(4.4,BIG),(4.4,4.4)],0.3)
W([(4.4,4.4),(4.4,TOP)],0.15)
W([(4.4,6.0),(WX,6.0)],0.12)
W([(7.4,6.0),(7.4,TOP)],0.12)
W([(8.8,6.0),(8.8,TOP)],0.12)
# east unit
EX=14.48
W([(EX,4.7),(25.8,4.7)],0.15)
W([(18.4,BIG),(18.4,4.7)],0.12)
W([(22.0,BIG),(22.0,4.7)],0.12)
W([(25.8,BIG),(25.8,6.0)],0.15)
W([(19.62,6.0),(27.2,6.0)],0.15)
W([(27.2,6.0),(30.6,6.0)],0.0)
W([(EX,7.25),(19.62,7.25)],0.15)
W([(19.62,6.0),(19.62,TOP)],0.12)
W([(21.9,6.0),(21.9,TOP)],0.12)
W([(23.3,6.0),(23.3,TOP)],0.12)
W([(27.2,6.0),(27.2,TOP)],0.15)
W([(30.6,BIG),(30.6,5.0)],0.3)
W([(30.6,5.0),(30.6,TOP)],0.0)
W([(30.6,5.0),(40,5.0)],0.3)
# remove the bogus: x=19.62 from 4.7 to 6.0 is hall interior -> fix
walls=[w for w in walls if not (w['path']==[list(G((19.62,4.7))),list(G((19.62,6.0)))] )]
labels=[]
def Lb(p,t,u=None):
    x=G(p); e={"at":list(x),"type":t}
    if u is not None: e["unit"]=u
    labels.append(e)
Lb((2.2,2.4),'balcony',0); Lb((2.2,6.4),'bedroom',0); Lb((7.8,2.4),'living',0)
Lb((8.0,5.2),'corridor',0); Lb((5.9,7.4),'bathroom',0); Lb((8.1,7.4),'storeroom',0); Lb((10.2,7.4),'kitchen',0)
Lb((16.5,2.6),'bedroom',1); Lb((20.2,2.6),'bedroom',1); Lb((23.9,2.6),'bedroom',1)
Lb((17,6),'corridor',1); Lb((16.5,8.3),'bathroom',1); Lb((20.8,7.0),'bathroom',1); Lb((22.6,7.5),'storeroom',1)
Lb((25.2,7.7),'bedroom',1); Lb((28.0,3.0),'living',1); Lb((28.0,8.0),'kitchen',1); Lb((32.7,7.2),'dining',1); Lb((32.7,2.9),'balcony',1)
doors=[]
def D(p,w,k='room'): doors.append({"at":list(G(p)),"width":w,"kind":k})
D((WX,5.2),1.0,'entrance'); D((4.4,5.2),0.8); D((8.0,4.4),0.9); D((5.9,6.0),0.8); D((8.1,6.0),0.8); D((10.2,6.0),0.8); D((4.4,2.4),0.9)
D((EX,6.0),1.0,'entrance'); D((17.6,4.7),0.8); D((21.2,4.7),0.8); D((25.0,4.7),0.8); D((24.5,6.0),0.8); D((25.8,5.35),0.9)
D((15.8,7.25),0.8); D((20.8,6.0),0.8); D((22.6,6.0),0.8); D((30.6,2.8),0.9); D((32.5,5.0),0.9)
out={"facade":F,"walls":walls,"labels":labels,"doors":doors}
json.dump(out,open('layout.json','w'))
