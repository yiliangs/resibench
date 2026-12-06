import json, math
from shapely.geometry import Polygon
from shapely import affinity

data = json.load(open('input.json'))
TH = 6.34  # rotate by +6.34 deg so long axis (83.66) becomes vertical

def rot(p):
    return affinity.rotate(p, TH, origin=(0,0))

outline = rot(Polygon(data['outline']))
print('outline bounds', [round(v,2) for v in outline.bounds])
pts = [rot(Polygon([p,p,p]).centroid) for p in []]
import shapely
r = []
for x,y in data['outline']:
    a = math.radians(TH)
    r.append((round(x*math.cos(a)-y*math.sin(a),2), round(x*math.sin(a)+y*math.cos(a),2)))
print('outline rotated:')
for p in r: print(p)
print('cores rotated:')
for c in data['cores']:
    poly = rot(Polygon(c['polygon']))
    print(c['type'], [round(v,2) for v in poly.bounds], 'area', round(poly.area,2))
    print([(round(x,2),round(y,2)) for x,y in poly.exterior.coords])
