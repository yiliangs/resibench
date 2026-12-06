import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, split
from render import render

data = json.load(open('input.json'))
outline = Polygon(data['outline'])
cores = [Polygon(c['polygon']) for c in data['cores']]
coreU = unary_union(cores)
ANG = math.radians(-16.22)
a = (math.cos(ANG), math.sin(ANG)); n = (-math.sin(ANG), math.cos(ANG))
def st(p): return (p[0]*a[0]+p[1]*a[1], p[0]*n[0]+p[1]*n[1])
def world(s,t): return (s*a[0]+t*n[0], s*a[1]+t*n[1])

# half-plane polygons in world via big box in st frame
def st_box(s0,t0,s1,t1):
    return Polygon([world(s0,t0),world(s1,t0),world(s1,t1),world(s0,t1)])

south = outline.intersection(st_box(-10,10,70,22.2))
north = outline.intersection(st_box(-10,23.6,70,40)).difference(coreU)
west  = outline.intersection(st_box(-10,10,7.5,40)).difference(coreU)
corr  = outline.intersection(st_box(-10,22.2,70,23.6))
print('south zone area', round(south.area,1))
print('north zone area (minus cores)', round(north.area,1))
print('west zone s<7.5 (minus cores)', round(west.area,1))
print('corridor band area', round(corr.area,1))
# north full-depth segments between stairs, t>23.6
for (s0,s1,name) in [(22.37,33.74,'S1-S2'),(38.58,50.03,'S2-S4'),(54.98,60.95,'E of S4'),(7.5,16.87,'recess')]:
    seg = outline.intersection(st_box(s0,23.6,s1,40)).difference(coreU)
    print('north seg', name, 'area', round(seg.area,1), 'slen', round(s1-s0,2))
# west block south of stair S3 (t<25.19) and east part
ws = outline.intersection(st_box(-10,10,12.5,25.19)).difference(coreU)
print('west-south (s<12.5,t<25.19) area', round(ws.area,1))
wn = outline.intersection(st_box(-10,27.73,7.5,40)).difference(coreU)
print('west-north (t>27.73,s<7.5) area', round(wn.area,1))
ww = outline.intersection(st_box(-10,10,0.8,40)).difference(coreU)
print('west-west (s<0.8) area', round(ww.area,1))

layers=[(outline,(235,235,235)),(corr,(255,230,150))]
for c,poly in zip(data['cores'],cores):
    col=(200,60,60) if c['type']=='staircase' else (60,90,200)
    layers.append((poly,col))
x0,y0,x1,y1=outline.bounds
render('zones.png',layers,(x0-1,y0-1,x1+1,y1+1),scale=14)
print('rendered zones.png')
