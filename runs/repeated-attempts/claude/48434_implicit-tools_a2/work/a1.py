from loc import *
from shapely.geometry import box
L=Polygon([tol(p) for p in d['outline']])
I=L.buffer(-0.2,join_style=2)
def ar(b): return round(I.intersection(b).area,1)
print('A v>11.05', ar(box(0,11.05,40,30)))
print('W strip 19-22.5 v7.1-10.95', ar(box(0,7.1,22.5,10.85)))
for vb in [-0.5,0,0.5,1,1.5]:
  print(vb,'B',ar(box(0,vb+0.05,40,6.9))+ar(box(27.7,6.9,40,8.0)),'C',ar(box(0,-7.5,40,vb-0.05)))
print('D v<-11.9', ar(box(0,-30,40,-11.9)))
print('W strip S u<20.5 v-11.9..-7.5', ar(box(0,-11.9,20.5,-7.5)))
