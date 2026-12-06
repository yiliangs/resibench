import json
import numpy as np
import shapely
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, polygonize, split

DATA = json.load(open('/home/agent/work/input.json'))
OUTLINE = Polygon(DATA['outline'])
CORES = []
for c in DATA['cores']:
    p = c['polygon']
    if isinstance(p, dict):
        g = Polygon(p['exterior'], p['holes'])
    else:
        g = Polygon(p)
    CORES.append((c['type'], g))
PROG = DATA['programme']


def interior(facade):
    return OUTLINE.buffer(-facade, join_style='mitre')


def wall_band(path, t):
    ls = LineString(path)
    if t <= 0:
        return ls.buffer(1e-9)
    return ls.buffer(t / 2.0, cap_style='flat', join_style='mitre', mitre_limit=4.0)


def rotate_frame(theta_deg, origin=(0.0, 0.0)):
    th = np.radians(theta_deg)
    c, s = np.cos(th), np.sin(th)
    R = np.array([[c, s], [-s, c]])  # world -> local
    o = np.array(origin)

    def to_local(pts):
        p = np.atleast_2d(np.asarray(pts, dtype=float))
        return (p - o) @ R.T

    def to_world(pts):
        p = np.atleast_2d(np.asarray(pts, dtype=float))
        return p @ R + o

    return to_local, to_world


def poly_local(g, to_local):
    if g.geom_type == 'Polygon':
        return Polygon(to_local(g.exterior.coords), [to_local(r.coords) for r in g.interiors])
    raise ValueError(g.geom_type)
