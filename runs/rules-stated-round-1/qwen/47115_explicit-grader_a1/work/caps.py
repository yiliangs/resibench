import json, math
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
data = json.load(open('input.json'))
outline = Polygon(data['outline'])
cores = unary_union([Polygon(c['polygon']) for c in data['cores']])
ANG = math.radians(-16.22)
a=(math.cos(ANG),math.sin(ANG)); n=(-math.sin(ANG),math.cos(ANG))
def world(s,t): return (s*a[0]+t*n[0], s*a[1]+t*n[1])
def stb(s0,t0,s1,t1): return Polygon([world(s0,t0),world(s1,t0),world(s1,t1),world(s0,t1)])
print('cores total', round(cores.area,2))
# west block: s<7.53 full height, plus south-west extension s<12.5,t<22.5
west = outline.intersection(stb(-10,10,7.53,40)).difference(cores)
westext = outline.intersection(stb(7.53,10,12.5,22.5)).difference(cores)
print('west s<7.53 usable polygon', round(west.area,1))
print('west ext s7.53-12.5,t<22.5', round(westext.area,1))
# south main bar t<22.5, s>7.53
south = outline.intersection(stb(7.53,10,70,22.5)).difference(cores)
print('south main polygon', round(south.area,1), 'slen', round(60.95-7.53,2))
# north between cores t>23.75
for s0,s1,nm in [(22.37,33.74,'S1-S2'),(38.58,50.03,'S2-S4'),(54.98,60.95,'E-S4'),(7.53,16.87,'recess')]:
    seg=outline.intersection(stb(s0,23.75,s1,40)).difference(cores)
    print('north',nm,'polygon',round(seg.area,1))
# corridor main band t22.5-23.75 s7.53-60.95
corr=outline.intersection(stb(7.53,22.5,60.95,23.75))
print('corridor main polygon', round(corr.area,1))
print('plate', round(outline.area,2))
