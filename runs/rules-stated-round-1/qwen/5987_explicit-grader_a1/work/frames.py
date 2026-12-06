import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import split, unary_union
import numpy as np

data = json.load(open('/home/agent/work/input.json'))
O = Polygon(data['outline'])

def frame(origin, deg):
    t = math.radians(deg)
    eU = np.array([math.cos(t), math.sin(t)])
    eV = np.array([-math.sin(t), math.cos(t)])
    o = np.array(origin)
    def to(p):
        d = np.array(p)-o
        return (float(d@eU), float(d@eV))
    def back(u,v):
        p = o + u*eU + v*eV
        return (float(p[0]), float(p[1]))
    return to, back

# lower wing frame: origin (14.61,0), across=26deg, along=116deg
Ato, Aback = frame((14.61,0.0), 26.0)
# upper wing frame: origin (0,37.08), across=21deg, along=-69deg (W increases downward)
def frameB():
    t = math.radians(21.0)
    eU = np.array([math.cos(t), math.sin(t)])
    eW = np.array([math.sin(t), -math.cos(t)])
    o = np.array([0.0,37.08])
    def to(p):
        d = np.array(p)-o
        return (float(d@eU), float(d@eW))
    def back(u,w):
        p = o + u*eU + w*eW
        return (float(p[0]), float(p[1]))
    return to, back
Bto, Bback = frameB()

splitline = LineString([(7.43,18.7),(16.92,23.33),(23.54,25.87)])
# extend ends slightly outside
p0 = np.array([7.43,18.7]); p1=np.array([16.92,23.33])
d0 = (p0-p1)/np.linalg.norm(p0-p1)
q0 = p0 + d0*3
p2 = np.array([23.54,25.87]); d2=(p2-p1)/np.linalg.norm(p2-p1)
q2 = p2 + d2*3
sl = LineString([tuple(q0), (16.92,23.33), tuple(q2)])
parts = split(O, sl)
print('n parts', len(parts.geoms))
for g in parts.geoms:
    c = g.centroid
    print('part area', round(g.area,2), 'centroid', (round(c.x,2),round(c.y,2)))
    if c.y < 22:
        low = g
    else:
        up = g
json.dump({'lower':[list(p) for p in low.exterior.coords], 'upper':[list(p) for p in up.exterior.coords]}, open('/home/agent/work/wings.json','w'))

print('\nLOWER wing in frame A (U across from west, V along from south):')
for p in low.exterior.coords:
    u,v = Ato(p)
    print(f'  ({u:6.2f},{v:6.2f})   world ({p[0]:.2f},{p[1]:.2f})')
print('\nUPPER wing in frame B (U across from west, W along from north):')
for p in up.exterior.coords:
    u,w = Bto(p)
    print(f'  ({u:6.2f},{w:6.2f})   world ({p[0]:.2f},{p[1]:.2f})')
print('\ncores lower (frame A):')
for i in (1,3):
    print(data['cores'][i]['type'], [tuple(round(x,3) for x in Ato(p)) for p in data['cores'][i]['polygon']])
print('cores upper (frame B):')
for i in (0,2):
    print(data['cores'][i]['type'], [tuple(round(x,3) for x in Bto(p)) for p in data['cores'][i]['polygon']])
