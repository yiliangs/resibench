import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
import numpy as np

DATA = json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
OUT = Polygon(DATA['outline'])
CORE = Polygon(DATA['cores'][0]['polygon'])

# main direction from long west edge (0,17.42)->(1.61,13.33)
ang = math.atan2(-4.09, 1.61)  # long axis, ~ -68.5 deg
# width axis u perpendicular: rotate long axis by +90
ua = ang + math.pi/2
U = np.array([math.cos(ua), math.sin(ua)])
V = np.array([math.cos(ang), math.sin(ang)])
O = np.array([0.0, 17.42])

def to_local(p):
    d = np.array(p) - O
    return (float(d @ U), float(d @ V))

def to_global(s, t):
    p = O + s*U + t*V
    return (round(float(p[0]), 2), round(float(p[1]), 2))

if __name__ == '__main__':
    print('angle deg', math.degrees(ua), math.degrees(ang))
    print('outline local:')
    for p in DATA['outline']:
        s,t = to_local(p)
        print(f'  ({s:6.2f},{t:6.2f})  global {p}')
    print('core local:')
    for p in DATA['cores'][0]['polygon']:
        s,t = to_local(p)
        print(f'  ({s:6.2f},{t:6.2f})')
    print('outline area', OUT.area, 'core area', CORE.area)
