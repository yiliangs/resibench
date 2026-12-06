import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from shapely import affinity

data = json.load(open('/home/agent/work/input.json'))
V = np.array(data['outline'])
TH = math.radians(-29.24)
R = np.array([[math.cos(TH), math.sin(TH)],[-math.sin(TH), math.cos(TH)]])
def rot(p):
    return np.array(p) @ R.T
W = rot(V)
out = Polygon(V)
print('perimeter', out.length, 'area', out.area)
for f in [0.25,0.3,0.32,0.35]:
    band = out.difference(out.buffer(-f))
    print('facade',f,'band area', round(band.area,2))
cores = [Polygon(c['polygon']) for c in data['cores']]
print('cores area', [round(c.area,2) for c in cores], sum(c.area for c in cores))
print('--- rotated outline ---')
for i,p in enumerate(W):
    print(i, round(p[0],2), round(p[1],2))
print('--- cores rot ---')
for c in data['cores']:
    print([ [round(x,2) for x in rot(p)] for p in c['polygon']])
# block cuts
for s0,s1,name in [(20.85,40,'B1'),(2.58,20.85,'B2'),(-16,2.58,'B3')]:
    # cut in rotated space
    Wr = W
    poly = Polygon(Wr)
    b = box(s0,-100,s1,100)
    piece = poly.intersection(b)
    print(name, 'gross area', round(piece.area,2), 'bounds', [round(x,2) for x in piece.bounds])
