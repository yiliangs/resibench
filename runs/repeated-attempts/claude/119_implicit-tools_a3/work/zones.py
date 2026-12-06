import json,sys; sys.path.insert(0,'/home/agent/tools')
from frames import mk
from shapely.geometry import Polygon
from shapely.ops import unary_union
LM,GM=mk(-11.48); LW,GW=mk(33.3)
M=lambda s,t: GM((s,t)); W=lambda x,y: GW((x,y))
d=json.load(open('input.json'))
plate=Polygon(d['outline']); inner=plate.buffer(-0.3,join_style=2)
cores=unary_union([Polygon(k['polygon']) for k in d['cores']])
S1=float(sys.argv[1]); S2=float(sys.argv[2]); S3=float(sys.argv[3]); Y0=float(sys.argv[4]); X1=float(sys.argv[5])
BIG=60
def poly(pts): return Polygon(pts)
# half planes as big polygons
wl_y0 = W(0,0)
UW1 = poly([W(0,Y0),W(BIG,Y0),W(BIG,40),W(0,40)]).intersection(poly([W(0,-40),W(30,-40),W(30,40),W(0,40)]))
lobW = poly([W(17.6,Y0),W(17.6,4.2),M(11.66,17.5),M(14.45,17.5),M(14.45,19.3),M(10,22),W(19.25,Y0)])
UW2 = poly([W(0,Y0),W(17.6,Y0),W(17.6,4.2),M(11.66,17.5),M(S1,17.5),M(S1,0),M(-20,0)])
UM1 = poly([M(S1,0),M(S1,17.5),M(14.45,17.5),M(14.45,40),M(S2,40),M(S2,0)])
lobE = poly([M(34.5,13.25),M(34.5,16),W(41.15,-14.0),W(41.15,-16.7),M(37.05,13.25)])
UM2 = poly([M(S2,0),M(S2,40),M(33.0,40),M(33.0,17.0),M(34.5,17.0),M(34.5,13.25),M(S3,13.25),M(S3,0)])
UE2 = poly([M(S3,0),M(S3,13.25),M(37.05,13.25),W(41.15,-16.7),W(41.15,-40),M(50,-10)])
UE1 = poly([W(X1,-40),W(X1,-16.7),W(41.15,-16.7),W(41.15,0),W(80,0),W(80,-40)])
tg={'UW1':(UW1,106),'UW2':(UW2,82),'UM1':(UM1,104),'UM2':(UM2,100),'UE2':(UE2,82),'UE1':(UE1,99),'lobW':(lobW,0),'lobE':(lobE,0)}
tot=0
for k,(p,t) in tg.items():
    a=p.intersection(inner).difference(cores)
    ai=a.buffer(-0.125,join_style=2).area
    tot+=a.area
    print(k, round(a.area,1), 'inset',round(ai,1),'*0.93=',round(ai*0.93,1),'target',t)
print('sum',tot, 'inner-cores', inner.difference(cores).area)
