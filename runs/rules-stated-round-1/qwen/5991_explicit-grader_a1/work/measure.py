import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
data = json.load(open('input.json'))
outline = Polygon(data['outline'])

# SW half axis 39.06 deg, NE half 45 deg. Use SE facade lines as reference.
# SW SE facade through (11.28,0.25) dir 39.06 ; NW facade through (7.63,20.24) dir 39.06
# NE SE facade through (27.5,11.54) dir 45.04 ; NW facade through (15.66,24.9) dir 44.0
def frame(origin, angdeg):
    a = math.radians(angdeg)
    u = (math.cos(a), math.sin(a))      # along axis (SW->NE)
    v = (-math.sin(a), math.cos(a))     # perpendicular, toward NW
    def to(p):
        dx,dy = p[0]-origin[0], p[1]-origin[1]
        return (dx*u[0]+dy*u[1], dx*v[0]+dy*v[1])  # (s along, t toward NW)
    return to

sw = frame((11.28,0.25), 39.06)
ne = frame((27.5,11.54), 45.04)
print('SW frame: s along axis from (11.28,0.25), t toward NW (SE facade t=0)')
for name, pts in [('NWfacade',[(7.63,20.24),(14.42,25.75),(0,17.01),(5.81,21.72)]),
                  ('SEfacade',[(11.28,0.25),(19.08,6.58),(24.43,10.92),(26.54,12.63)]),
                  ('stair1',data['cores'][3]['polygon']),
                  ('elev1',data['cores'][1]['polygon'])]:
    print(name, [(round(sw(p)[0],2), round(sw(p)[1],2)) for p in pts])
print('NE frame: s along axis from (27.5,11.54), t toward NW')
for name, pts in [('NWfacade',[(15.66,24.9),(19.67,28.77),(20.82,33.05),(26.22,38.28)]),
                  ('SEfacade',[(27.5,11.54),(34.21,18.27),(41.52,25.59)]),
                  ('stair2',data['cores'][2]['polygon']),
                  ('elev2',data['cores'][0]['polygon'])]:
    print(name, [(round(ne(p)[0],2), round(ne(p)[1],2)) for p in pts])
