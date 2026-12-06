import math, json
from shapely.geometry import Polygon
O=[[0.17, 5.82], [0.0, 5.88], [3.11, 14.27], [3.94, 16.52], [4.04, 16.48], [4.05, 16.51], [11.03, 13.92], [12.54, 13.36], [12.66, 13.7], [12.73, 13.88], [13.02, 14.65], [13.17, 15.08], [13.18, 15.08], [13.26, 15.3], [22.28, 11.96], [22.61, 11.84], [18.76, 1.46], [18.75, 1.46], [18.66, 1.21], [18.65, 1.19], [16.83, 1.86], [16.34, 2.04], [15.58, 0.0], [14.63, 0.35], [13.13, 0.91], [13.42, 1.71], [9.3, 3.24], [8.69, 1.6], [8.58, 1.28], [7.26, 1.77], [4.42, 2.82], [4.15, 2.92], [3.86, 2.13], [1.4, 3.04], [1.92, 4.44], [2.16, 5.08]]
C=[[9.49, 11.79], [11.79, 10.93], [10.22, 6.68], [7.91, 7.54]]
a=math.radians(20.36)
ca,sa=math.cos(a),math.sin(a)
def fwd(p): x,y=p; return (round(x*ca-y*sa,3), round(x*sa+y*ca,3))
for p in O: print(p, fwd(p))
print('core',[fwd(p) for p in C])
print(Polygon(O).area)
L=Polygon([fwd(p) for p in O])
from shapely.geometry import box
inner=L.buffer(-0.3,join_style=2)
for xs in [8.0,8.86,9.5,10]:
  print(xs, inner.intersection(box(-5,0,xs,30)).area, inner.intersection(box(xs,0,30,30)).area)
