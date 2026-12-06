import json,sys; from shapely.geometry import Polygon, box
from shapely.ops import unary_union
d=json.load(open('input.json'))
o=Polygon(d['outline']); inner=o.buffer(-0.3,join_style=2)
cores=unary_union([Polygon(c['polygon']).buffer(0.13,join_style=2) for c in d['cores']])
avail=inner.difference(cores)
yAB,yBC,yCD,xDE,xEF,xFG=map(float,sys.argv[1:7])
A=Polygon([(-1,29.6),(7.5,29.6),(7.6,yAB),(14,yAB),(14,39),(-1,39)])
B=Polygon([(-1,yBC),(14,yBC),(14,yAB),(7.6,yAB),(7.5,29.6),(-1,29.6)])
D=box(-1,-1,xDE,yCD).union(box(xDE,10.6,11.0,yCD))
C=box(-1,yCD,14,yBC).union(box(11.0,11.5,14.5,yCD))
E=box(xDE,-1,xEF,14).difference(D).difference(C)
F=box(xEF,-1,28.9,13).union(box(28.9,-1,xFG,6.45))
G=box(28.9,6.45,40,16).union(box(xFG,-1,40,6.45)).union(box(27,13,28.9,16))
R=dict(A=A,B=B,C=C,D=D,E=E,F=F,G=G)
tot=0
for k,r in R.items():
  a=avail.intersection(r).area; tot+=a; print(k,round(a,1),end='  ')
print(round(tot,1), round(avail.area,1))
