import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, box, Point
from shapely.ops import unary_union, polygonize

data = json.load(open('/home/agent/work/input.json'))
top = np.array([38.77,13.65]) - np.array([3.64,22.75])
bot = np.array([35.29,0.02]) - np.array([3.64,8.33])
dvec = (top/np.linalg.norm(top) + bot/np.linalg.norm(bot)); dvec /= np.linalg.norm(dvec)
nvec = np.array([-dvec[1], dvec[0]]); o = np.array([3.64, 8.33])
def to_uv(p):
    q = np.array(p) - o; return (float(q@dvec), float(q@nvec))
def to_xy(p):
    q = o + p[0]*dvec + p[1]*nvec; return (round(float(q[0]),2), round(float(q[1]),2))
outline_uv = Polygon([to_uv(p) for p in data['outline']])
inner = outline_uv.buffer(-0.3, join_style=2)
cores_uv = [Polygon([to_uv(p) for p in c['polygon']]) for c in data['cores']]
cores = unary_union(cores_uv)

# ---- walls in uv: (path, thickness) ----
W = []
def wall(pts, t): W.append((pts, t))
# corridor
wall([(3.66,4.50),(25.39,4.50)], 0.12)
wall([(3.66,5.88),(14.0,5.88)], 0.12)
wall([(14.0,5.89),(25.39,5.89)], 0.12)
wall([(3.66,4.50),(3.66,5.88)], 0.20)
wall([(25.39,4.50),(25.39,5.89)], 0.20)
# stair1 core
wall([(3.56,7.22),(9.20,7.22)], 0.20)
wall([(9.20,7.22),(9.20,5.88)], 0.20)
wall([(10.86,5.88),(10.86,9.53)], 0.20)
wall([(3.56,9.53),(10.86,9.53)], 0.20)
wall([(3.56,7.22),(3.56,9.53)], 0.20)
# stair2 core
wall([(20.01,7.23),(25.49,7.23)], 0.20)
wall([(20.01,5.89),(20.01,7.23)], 0.20)
wall([(18.21,5.89),(18.21,9.54)], 0.20)
wall([(18.21,9.54),(25.49,9.54)], 0.20)
wall([(25.49,7.23),(25.49,9.54)], 0.20)
# shaft
wall([(21.85,4.12),(21.85,4.50)], 0.20)
wall([(23.70,4.12),(23.70,4.50)], 0.20)
wall([(21.85,4.12),(23.70,4.12)], 0.20)
# demising
wall([(-3.9,5.80),(3.66,5.80)], 0.20)          # west split w=5.8
wall([(8.30,4.50),(8.30,-0.2)], 0.20)          # below st1 split g=8.3
wall([(6.50,9.53),(6.50,14.2)], 0.20)          # above st1 split a=6.5
wall([(25.39,4.50),(25.39,-0.2)], 0.20)        # ML/EL below st2
wall([(25.39,7.23),(25.39,7.80),(33.2,7.80)], 0.20)  # east split e=7.8
wall([(18.31,9.54),(18.31,14.2)], 0.20)        # MU/EU above st2

def wall_poly(pts, t):
    if t == 0: return LineString(pts).buffer(0.001, cap_style=2)
    return LineString(pts).buffer(t/2, cap_style=2, join_style=2)
walls_u = unary_union([wall_poly(p,t) for p,t in W])
free = inner.difference(cores).difference(walls_u)
comps = list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
comps = [c for c in comps if c.area > 0.05]
comps.sort(key=lambda c:-c.area)
print('n comps', len(comps), 'total free', sum(c.area for c in comps))
for i,c in enumerate(comps):
    cx,cy = c.representative_point().x, c.representative_point().y
    print(i, 'area %.2f'%c.area, 'centroid uv (%.2f,%.2f)'%(cx,cy), 'bounds', tuple(round(v,2) for v in c.bounds))
json.dump({'W':W}, open('/home/agent/work/walls_uv.json','w'))
