import json, math
import numpy as np
from shapely.geometry import Polygon, MultiPolygon, LineString, box
from shapely.ops import unary_union
from shapely import affinity

DATA = json.load(open('/home/agent/work/input.json'))

def poly(p):
    if isinstance(p, dict):
        return Polygon(p['exterior'], p.get('holes', []))
    return Polygon(p)

OUTLINE = poly(DATA['outline'])
CORES = [(c['type'], poly(c['polygon'])) for c in DATA['cores']]

# estimate building angle from long edges
def edge_angle(a, b):
    return math.atan2(b[1]-a[1], b[0]-a[0])

# bottom edge (2.11,0.87)->(16.24,0)
ang = edge_angle([2.11,0.87],[16.24,0.0])
THETA = ang  # rotation of local x axis relative to world
ORIGIN = np.array([2.11, 0.87])
R = np.array([[math.cos(THETA), -math.sin(THETA)],[math.sin(THETA), math.cos(THETA)]])

def to_local_pts(pts):
    p = np.array(pts) - ORIGIN
    return p @ R  # R^T applied via p@R since R orthonormal: local = R^{-1}(p) = R^T p ; p@R == R^T p for row vectors

def to_world_pts(pts):
    p = np.array(pts)
    return p @ R.T + ORIGIN

def L(geom):
    if geom.geom_type == 'Polygon':
        ext = to_local_pts(list(geom.exterior.coords))
        holes = [to_local_pts(list(h.coords)) for h in geom.interiors]
        return Polygon(ext, holes)
    if geom.geom_type == 'MultiPolygon':
        return MultiPolygon([L(g) for g in geom.geoms])
    raise ValueError(geom.geom_type)

def W(geom):
    if geom.geom_type == 'Polygon':
        ext = to_world_pts(list(geom.exterior.coords))
        holes = [to_world_pts(list(h.coords)) for h in geom.interiors]
        return Polygon(ext, holes)
    if geom.geom_type == 'MultiPolygon':
        return MultiPolygon([W(g) for g in geom.geoms])
    raise ValueError(geom.geom_type)

OUTLINE_L = L(OUTLINE)
CORES_L = [(t, L(g)) for t, g in CORES]

if __name__ == '__main__':
    print('theta deg', math.degrees(THETA))
    print('outline local bounds', OUTLINE_L.bounds, 'area', OUTLINE_L.area)
    for t, g in CORES_L:
        print('core', t, 'bounds', tuple(round(v,3) for v in g.bounds), 'area', round(g.area,2))
    print('plate', OUTLINE.area)
    # print outline local vertices rounded
    print('outline local:')
    for x, y in list(OUTLINE_L.exterior.coords):
        print(round(x,3), round(y,3))
