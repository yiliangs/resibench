import json, math
from shapely.geometry import Polygon, LineString, Point, MultiLineString
from shapely.ops import polygonize, unary_union
from shapely import affinity

DATA = json.loads(open('/home/agent/work/prompt.md').read().split('```json')[1].split('```')[0])
OUTLINE = DATA['outline']
CORES = DATA['cores']
PROG = DATA['programme']

# strip-aligned frame
import numpy as np
O = np.array([0.0, 6.64])
d = np.array([9.21-0.19, 20.66-6.93]); d = d/np.linalg.norm(d)
n = np.array([d[1], -d[0]])
def to_uv(p):
    v = np.array(p)-O
    return (float(v@d), float(v@n))
def to_xy(uv):
    p = O + uv[0]*d + uv[1]*n
    return (round(float(p[0]),2), round(float(p[1]),2))

if __name__ == '__main__':
    print('d', d, 'n', n)
    print('outline uv:')
    for p in OUTLINE:
        u,v = to_uv(p)
        print(f'  ({u:6.2f},{v:6.2f})  xy={p}')
    print('cores uv:')
    for c in CORES:
        pts = c['polygon'] if isinstance(c['polygon'], list) else c['polygon']['exterior']
        uvs = [to_uv(p) for p in pts]
        us=[q[0] for q in uvs]; vs=[q[1] for q in uvs]
        print(f"  {c['type']}: u[{min(us):.2f},{max(us):.2f}] v[{min(vs):.2f},{max(vs):.2f}]  {[(round(a,2),round(b,2)) for a,b in uvs]}")
    poly = Polygon(OUTLINE)
    print('plate area', poly.area)
    for f in (0.2,0.25,0.3):
        print('facade',f,'interior area', poly.buffer(-f).area)
