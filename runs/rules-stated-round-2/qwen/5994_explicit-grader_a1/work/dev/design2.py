import sys, math, json, pickle
sys.path.insert(0, '/home/agent/work/dev')
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union, transform as sh_transform, polygonize
from geom import outline, cores, DATA

FAC=0.3
def rot(deg):
    a=math.radians(deg)
    return lambda x,y,z=None:(x*math.cos(a)-y*math.sin(a), x*math.sin(a)+y*math.cos(a))
L2W=rot(26.4); U2W=rot(21.3)
W2L=rot(-26.4); W2U=rot(-21.3)
cores_u=unary_union(cores)
interior=outline.buffer(-FAC).difference(cores_u)
P1=(7.82,18.29); P2=(28.0,27.36)
dx,dy=P2[0]-P1[0],P2[1]-P1[1]; L=math.hypot(dx,dy); ux,uy=dx/L,dy/L
nx,ny=-uy,ux
A=(P1[0]-ux*80,P1[1]-uy*80); B=(P1[0]+ux*80,P1[1]+uy*80)
bend=LineString([A,B])
def T(segs,tw): return [LineString([sh_transform(tw,Point(a)).coords[0],sh_transform(tw,Point(b)).coords[0]]) for a,b in segs]
def B(x0,y0,x1,y1,tw): return sh_transform(tw,box(x0,y0,x1,y1))

Lcuts=[((26.9,-8),(26.9,7.5)),((28.17,-8),(28.17,7.5)),((15,6.8),(26.9,6.8)),
 ((15,7.5),(40,7.5)),((26.9,-1),(28.17,-1)),((28.17,1.71),(40,1.71)),
 ((28.17,6.11),(40,6.11)),((31.68,1.71),(31.68,3.24)),((28.17,3.24),(31.68,3.24))]
Ucuts=[((24.1,14),(24.1,25)),((25.35,14),(25.35,36)),((13,18.3),(40,18.3)),
 ((13,23),(24.1,23)),((24.1,18.3),(25.35,18.3)),((25.35,21.55),(40,21.55)),
 ((25.35,25.96),(40,25.96)),((25.35,23.75),(27.35,23.75)),((27.35,23.75),(27.35,25)),
 ((24.1,25),(27.35,25)),((24.1,25),(24.1,36)),((25.35,19.5),(34.34,19.5)),((34.34,19.5),(34.34,21.55))]
allcuts=T(Lcuts,L2W)+T(Ucuts,U2W)+[bend]
faces=[f for f in polygonize(unary_union([interior.boundary]+allcuts)) if f.area>0.02 and interior.contains(f.representative_point())]

terr=[]
def addT(name,unit,polys): terr.append((name,unit,unary_union(polys)))
addT('corridor',None,[B(26.9,-1,28.17,7.5,L2W),B(28.17,6.11,40,7.5,L2W),B(28.17,1.71,30.14,6.11,L2W),
                      B(24.1,18.3,25.35,25,U2W),B(25.35,23.75,27.35,25,U2W),B(25.35,19.5,34.34,21.55,U2W)])
addT('U1',1,[B(15,-8,28.17,6.8,L2W)])
addT('U2',2,[B(28.17,-8,40,1.71,L2W),B(31.68,1.71,40,3.24,L2W)])
addT('U0',0,[B(15,7.5,40,13,L2W),B(15,6.8,26.9,7.5,L2W)])
addT('U5',5,[B(13,23,24.1,36,U2W),B(24.1,25,25.35,36,U2W)])
addT('U4',4,[B(13,14,24.1,23,U2W),B(25.35,14,35.5,19.5,U2W)])
addT('U3',3,[B(25.35,25.96,40,36,U2W),B(34.34,19.5,40,21.55,U2W)])

from collections import defaultdict
groups=defaultdict(list)
for f in faces:
    c=f.representative_point()
    hit=None
    for name,unit,tp in terr:
        if tp.contains(c): hit=(name,unit); break
    if hit is None:
        best=None;bd=1e9
        for name,unit,tp in terr:
            if name=='corridor':continue
            d=tp.distance(c)
            if d<bd:bd=d;best=(name,unit)
        hit=best if bd<0.6 else ('?',None)
    groups[hit].append(f)
for a,fs in sorted(groups.items(),key=lambda kv:str(kv[0])):
    print(a,'n=',len(fs),'gross=',round(sum(f.area for f in fs),1))
pickle.dump((faces,groups,terr),open('/home/agent/work/dev/faces.pkl','wb'))
