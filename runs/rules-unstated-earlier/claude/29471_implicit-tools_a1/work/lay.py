import json,math
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union,polygonize
exec(open('rot.py').read().split("s=math")[0])
s=math.sqrt(.5)
def X(p): u,w=p; return [round((u+w)*s,2), round((u-w)*s,2)]
F=0.3
import sys
A=float(sys.argv[1]) if len(sys.argv)>1 else 1.6   # half corridor width
UL=14.3  # living depth line
K=7.3; S=float(sys.argv[2]) if len(sys.argv)>2 else 4.4; B=6.3; H=4.0; BU=15.9
walls=[]; labels=[]; doors=[]
def W(path,t): walls.append({"path":[X(p) for p in path],"thickness":t})
def L(p,t,u=None):
    d={"at":X(p),"type":t}
    if u is not None: d["unit"]=u
    labels.append(d)
def D(p,wd,k="room"): doors.append({"at":X(p),"width":wd,"kind":k})
# corridor / unit walls
W([(10.15,0),(UL,0)],0.25)
W([(18.52,-2.6),(18.52,-A),(UL,-A),(UL,A),(18.52,A),(18.52,2.6)],0.25)
for sg,u in ((-1,0),(1,1)):
    W([(10.15,sg*A),(UL,sg*A)],0.25)
    # living/kitchen row
    W([(UL,sg*A),(UL,sg*9.98)],0.25)  # hmm overlap ok
    W([(10.15,sg*K),(UL,sg*K)],0)
    W([(UL,sg*B),(18.52,sg*B)],0.12)
    W([(16.0,sg*A),(16.0,sg*B)],0.12)
    W([(16.0,sg*S),(18.52,sg*S)],0.12)
    L((12.3,sg*(A+K)/2),"living",u); L((12.3,sg*(K+9.2)/2),"kitchen",u)
    L((12.3,sg*A/2),"balcony",u)
    L((16.5,sg*8),"bedroom",u); L((17.2,sg*(S+A)/2),"bathroom",u)
    L((17.2,sg*(B+S)/2),"storeroom",u); L((15.15,sg*4),"corridor",u)
    D((13.0,sg*A),0.9); D((UL,sg*3.0),0.9); D((15.15,sg*B),0.8); D((16.0,sg*3.0),0.8); D((16.0,sg*(S+B)/2),0.7)
    D((15.15,sg*A),1.0,"entrance")
L((16.5,0),"corridor")
out={"facade":F,"walls":walls,"labels":labels,"doors":doors}
json.dump(out,open('layout.json','w'))
# evaluate
outline=Polygon(d['outline']); inner=outline.buffer(-F,join_style=2)
cores=unary_union([Polygon(c['polygon']) for c in d['cores']])
bands=[LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2) if w['thickness']>0 else LineString(w['path']).buffer(0.001,cap_style=2) for w in walls]
free=inner.difference(unary_union(bands)).difference(cores)
geoms=list(free.geoms) if hasattr(free,'geoms') else [free]
tot={}
for g in geoms:
    labs=[l for l in labels if g.contains(Point(l['at']))]
    print(round(g.area,2), [(l['type'],l.get('unit')) for l in labs])
    for l in labs:
        if l['type']!='balcony' and 'unit' in l: tot[l['unit']]=tot.get(l['unit'],0)+g.area
print(tot)
for g in geoms:
    if not any(g.contains(Point(l['at'])) for l in labels): print('empty',round(g.area,2),[round(c,2) for c in g.centroid.coords[0]], g.bounds)
