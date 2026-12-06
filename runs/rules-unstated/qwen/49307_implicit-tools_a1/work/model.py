from geo import *
from shapely.geometry import box, Polygon, LineString, Point
from shapely.ops import transform as shp_transform, unary_union
import shapely, numpy as np, json

def ab(g): return shapely.ops.transform(lambda x,y:(x*VA[0]+y*VA[1], x*UB[0]+y*UB[1]), g)
def xy(g): return shapely.ops.transform(lambda a,b:(a*VA[0]+b*UB[0], a*VA[1]+b*UB[1]), g)
OUTab=ab(OUT)
C0=Polygon(ab(CORES[0]).exterior); C1=Polygon(ab(CORES[1]).exterior)
minx,miny,maxx,maxy=OUTab.bounds
FAC=0.3
INNER=OUTab.buffer(-FAC)   # inside facade
FACband=OUTab.difference(INNER)

def gross(a0,a1,corridor_b0,stair=None):
    p=INNER.intersection(box(a0,miny-1,a1,corridor_b0))
    if stair is not None: p=p.difference(stair)
    return p.area

# single-loaded top corridor b[CB,33.7]; units below b[21,CB], notched at stairs
CB=32.3
# search 3 boundaries for 4 units (unit0 left ... unit3 right)
# stairs notch: stair0 a[-11.73,-9.14], stair1 a[5.36,7.96] occupy b>=28.6
def unitg(a0,a1):
    p=INNER.intersection(box(a0,miny-1,a1,CB))
    p=p.difference(C0).difference(C1)
    return p.area
print('CB',CB,'inner bounds',INNER.bounds)
best=None
for A0 in np.arange(-13.5,-11.0,0.25):
 for A1 in np.arange(-3.0,0.5,0.25):
  for A2 in np.arange(7.5,10.5,0.25):
    g=[unitg(-22.77,A0),unitg(A0,A1),unitg(A1,A2),unitg(A2,19.08)]
    # net estimate: gross - internal walls(~14) ; facade already removed via INNER
    net=[x-14 for x in g]
    err=sum((n-t)**2 for n,t in zip(net,[104,105,87,87]))
    if best is None or err<best[0]:
        best=(err,A0,A1,A2,g,net)
print('best',best)
