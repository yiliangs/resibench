import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

data = json.loads(open('/home/agent/work/prompt.md').read().split('```json')[1].split('```')[0])
outline = data['outline']
core = data['cores'][0]['polygon']

# building axis from long facade edge (0,8.53)->(6.99,0)
import numpy as np
O = np.array([6.99, 0.0])
d = np.array([6.99-0.0, 0.0-8.53])  # (6.99,-8.53)
u = np.array([-d[1], d[0]]); u = u/np.linalg.norm(u)   # along building
n = np.array([-u[1], u[0]])                            # across building
print("u", u, "n", n)
def st(p):
    v = np.array(p)-O
    return (round(float(v@u),3), round(float(v@n),3))
print("OUTLINE in (s,t):")
for p in outline:
    print(p, st(p))
print("CORE exterior in (s,t):")
for p in core['exterior']:
    print(p, st(p))
poly = Polygon(outline)
print("plate area", poly.area)
cp = Polygon(core['exterior'], core['holes'])
print("core area", cp.area)
print("core bounds st:", [st(p) for p in core['exterior']])
interior = poly.buffer(-0.3, join_style=2, mitre_limit=10)
print("interior area (facade .3)", interior.area)
print("interior minus core", interior.difference(cp).area)
