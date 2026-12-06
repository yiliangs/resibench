import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize
from shapely import affinity

data = json.load(open('/home/agent/work/input.json'))
OUT = data['outline']
CORE = data['cores'][0]['polygon']
p0 = np.array([0.0, 8.28]); p1 = np.array([17.18, 21.62])
U = (p1 - p0); U /= np.linalg.norm(U)
V = np.array([-U[1], U[0]])
ORIGIN = np.array([6.42, 0.0])

def to_uv(p):
    d = np.array(p, float) - ORIGIN
    return (float(d @ U), float(d @ V))

def to_xy(p):
    q = ORIGIN + p[0]*U + p[1]*V
    return (float(q[0]), float(q[1]))

OUT_UV = [to_uv(p) for p in OUT]
CORE_UV = [to_uv(p) for p in CORE]
PLATE = Polygon(OUT_UV)
COREPOLY = Polygon(CORE_UV)
