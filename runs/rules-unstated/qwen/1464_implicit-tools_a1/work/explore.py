import json, math
from shapely.geometry import Polygon, MultiPolygon
from shapely.ops import unary_union

INPUT = json.load(open('/home/agent/work/input.json'))

outline = INPUT['outline']
# local frame from west facade
p0 = (0.34, 7.0); p1 = (29.23, 61.33)
dx, dy = p1[0]-p0[0], p1[1]-p0[1]
L = math.hypot(dx, dy)
u = (dx/L, dy/L); v = (u[1], -u[0])
O = p0
def to_local(p):
    x, y = p[0]-O[0], p[1]-O[1]
    return (x*u[0]+y*u[1], x*v[0]+y*v[1])
def to_global(s, t):
    return (O[0]+s*u[0]+t*v[0], O[1]+s*u[1]+t*v[1])

print("angle deg", math.degrees(math.atan2(u[1], u[0])))
ol = [to_local(p) for p in outline]
print("outline local bbox s", min(p[0] for p in ol), max(p[0] for p in ol),
      "t", min(p[1] for p in ol), max(p[1] for p in ol))
poly = Polygon(outline)
print("plate area", poly.area)
for c in INPUT['cores']:
    pts = c['polygon']
    if isinstance(pts, dict):
        ext = pts['exterior']
    else:
        ext = pts
    loc = [to_local(p) for p in ext]
    ss = [p[0] for p in loc]; ts = [p[1] for p in loc]
    print(c['type'], "s[%.2f,%.2f] t[%.2f,%.2f] area=%.2f" % (min(ss), max(ss), min(ts), max(ts), Polygon(ext).area))
    print("   ", [(round(a,2), round(b,2)) for a,b in loc])
