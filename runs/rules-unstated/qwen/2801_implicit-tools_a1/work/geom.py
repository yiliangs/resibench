import json, math
import numpy as np
from shapely.geometry import Polygon, MultiPolygon, Point, LineString
from shapely.ops import unary_union

DATA = json.load(open('/home/agent/work/input.json'))
OUT = Polygon(DATA['outline'])

def core_poly(c):
    p = c['polygon']
    if isinstance(p, dict):
        return Polygon(p['exterior'], p.get('holes', []))
    return Polygon(p)

CORES = [core_poly(c) for c in DATA['cores']]

# rotated frame: long axis L, cross axis W
L = np.array([0.1632, 0.9866]); L = L/np.linalg.norm(L)
W = np.array([L[1], -L[0]])
O = np.array([0.96, 2.08])

def to_frame(p):
    d = np.array(p) - O
    return np.array([d @ L, d @ W])

def to_real(ab):
    a, b = ab
    return O + a*L + b*W

def poly_frame(poly):
    return np.array([to_frame(p) for p in poly.exterior.coords])

if __name__ == '__main__':
    print('plate area', OUT.area, 'bounds', OUT.bounds)
    f = poly_frame(OUT)
    print('frame a range', f[:,0].min(), f[:,0].max())
    print('frame b range', f[:,1].min(), f[:,1].max())
    for c, cp in zip(DATA['cores'], CORES):
        ff = poly_frame(cp)
        print(c['type'], 'area=%.2f'%cp.area,
              'a=[%.2f,%.2f]'%(ff[:,0].min(), ff[:,0].max()),
              'b=[%.2f,%.2f]'%(ff[:,1].min(), ff[:,1].max()))
        print('   frame verts', np.round(ff,2).tolist())
