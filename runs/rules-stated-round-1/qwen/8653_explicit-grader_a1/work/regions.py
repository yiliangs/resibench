import json, math
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
data=json.load(open('input.json'))
th=-9.75
c=math.cos(math.radians(th)); s=math.sin(math.radians(th))
def xy(u,v): return (c*u - s*v, s*u + c*v)
def rect(u0,v0,u1,v1): return Polygon([xy(u0,v0),xy(u1,v0),xy(u1,v1),xy(u0,v1)])
out=Polygon(data['outline']); R=out.buffer(-0.3)
cores=[]
for core in data['cores']:
    p=core['polygon']
    if isinstance(p,dict): p=p['exterior']
    cores.append(Polygon(p))
CU=unary_union(cores)
def net(poly): return poly.intersection(R).difference(CU).area
# core band v 14.62-17.83 ; corridor v17.83-19.03 u7.83-46.54
print("interior",R.area,"cores",CU.area)
print("corridor", net(rect(7.83,17.83,46.54,19.03)))
# candidate units
U0=rect(-1.4,14.62,7.83,22.3)
U2=rect(-1.4,10.2,11.5,14.62)
U1=rect(11.5,10.2,25.89,17.83)
pocket=rect(25.89,10.2,30.1,14.62)
U3=rect(30.1,10.2,37.0,17.83)
U5=rect(37.0,10.2,43.96,17.83)
U4=rect(43.96,10.2,57.4,22.2)  # right flare full depth + south ext
for name,p,tgt in [("U0",U0,64),("U2",U2,47),("U1",U1,97),("pocket",pocket,0),("U3",U3,47),("U5",U5,47),("U4",U4,97)]:
    print(name, round(net(p),1), "target",tgt)
print("sum units excl pocket", round(net(U0)+net(U2)+net(U1)+net(U3)+net(U5)+net(U4),1))
