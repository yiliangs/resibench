import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, split
from shapely import affinity

D = json.load(open('/home/agent/work/input.json'))
OUT = Polygon(D['outline'])
p0 = np.array([0.0, 10.67]); p1 = np.array([58.49, 0.0])
ANG = math.atan2(*(p1 - p0)[::-1])
c, s = math.cos(-ANG), math.sin(-ANG)
R = np.array([[c, -s], [s, c]])
def rot(p): return tuple(R @ np.array(p))
def unrot(p): return tuple(R.T @ np.array(p))
ROUT = Polygon([rot(p) for p in D['outline']])
CORES = [Polygon([rot(q) for q in co['polygon']]) for co in D['cores']]
CORES_REAL = [Polygon(co['polygon']) for co in D['cores']]

def facade_end(u, top):
    line = LineString([(u, -5), (u, 30)])
    inter = ROUT.boundary.intersection(line)
    pts = [rot((0,0))]
    vs = []
    if inter.is_empty: return None
    geoms = inter.geoms if hasattr(inter, 'geoms') else [inter]
    for g in geoms:
        if g.geom_type == 'Point': vs.append(g.y)
        elif g.geom_type == 'LineString': vs += [p[1] for p in g.coords]
    if not vs: return None
    return (u, max(vs) - 0.12) if top else (u, min(vs) + 0.12)

FAC = 0.3
T_CORE = 0.15
T_DEM = 0.2
T_PART = 0.1

# core group bboxes (rotated)
def bbox(ids):
    xs=[]; ys=[]
    for i in ids:
        b=CORES[i].bounds; xs+=[b[0],b[2]]; ys+=[b[1],b[3]]
    return min(xs),min(ys),max(xs),max(ys)
GW = bbox([2,4,5,11,14,17])
GM = bbox([1,8,9,10,13,16])
GE = bbox([0,3,6,7,12,15])
print('W bbox', [round(x,3) for x in GW])
print('M bbox', [round(x,3) for x in GM])
print('E bbox', [round(x,3) for x in GE])
