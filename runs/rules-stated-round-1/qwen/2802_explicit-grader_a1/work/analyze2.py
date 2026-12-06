import json, math
from shapely.geometry import Polygon, LineString
from shapely.ops import transform
data = json.load(open('/home/agent/work/input.json'))
theta = 80.5989115022102
r = math.radians(90-theta); c,s = math.cos(r), math.sin(r)
def rot_poly(poly):
    return transform(lambda x,y: (c*x - s*y, s*x + c*y), poly)
O = rot_poly(Polygon(data['outline']))
vs = [(round(x,3),round(y,3)) for x,y in O.exterior.coords]
for i,v in enumerate(vs): print(i,v)
print('bounds', O.bounds)
# fine width profile
for yp in [x/10 for x in range(20,465,5)]:
    inter = O.intersection(LineString([(-5,yp),(30,yp)]))
    if inter.is_empty: continue
    segs = [inter] if inter.geom_type=='LineString' else list(inter.geoms)
    bb = [(round(g.bounds[0],2), round(g.bounds[2],2)) for g in segs]
    if bb != [(0.57,13.73)]:
        print(yp, bb)
