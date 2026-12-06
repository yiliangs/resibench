import json, math, io
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union

TXT = open('/home/agent/work/prompt.md').read()
DATA = json.loads(TXT.split('```json')[1].split('```')[0].strip())
OUT = Polygon(DATA['outline'])

def poly(p):
    if isinstance(p, dict):
        return Polygon(p['exterior'], p.get('holes', []))
    return Polygon(p)

CORES = [poly(c['polygon']) for c in DATA['cores']]

# rotation: local x along long axis (down-right in global), local y perpendicular
TH = math.radians(-24.75)
C, S = math.cos(TH), math.sin(TH)
# local = R(-TH) * global  ; global = R(TH) * local
def to_local(p):
    x, y = p
    return (C * x + S * y, -S * x + C * y)
def to_global(p):
    x, y = p
    return (C * x - S * y, S * x + C * y)

def L(g):
    from shapely.ops import transform
    return transform(lambda x, y, z=None: tuple(np.array([to_local((xx, yy)) for xx, yy in zip(x, y)]).T), g)

def loc_outline():
    return L(OUT)

if __name__ == '__main__':
    lo = loc_outline()
    print('local bbox', lo.bounds)
    print('local outline:')
    for p in lo.exterior.coords:
        print('  %.3f %.3f' % p)
    for c, name in zip(CORES, [c['type'] for c in DATA['cores']]):
        lc = L(c)
        print(name, ['%.2f %.2f' % p for p in lc.exterior.coords], 'area %.2f' % c.area)
    print('total core area', sum(c.area for c in CORES))
