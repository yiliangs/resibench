import math, json
from shapely.geometry import Polygon, LineString, MultiPolygon
from shapely.ops import polygonize, unary_union
from shapely import affinity

OUT = [[1.73,13.11],[2.0,13.32],[2.63,13.8],[0.13,17.07],[0.0,17.24],[2.11,18.86],[2.28,18.63],[2.58,18.86],[4.94,20.67],[4.93,20.68],[5.04,20.77],[5.05,20.75],[8.6,23.47],[8.6,23.48],[8.9,23.71],[12.08,19.56],[12.09,19.57],[12.17,19.47],[12.3,19.57],[14.21,17.07],[14.57,17.34],[14.74,17.48],[14.73,17.5],[15.03,17.73],[15.05,17.71],[15.29,17.41],[15.28,17.4],[17.09,15.04],[16.79,14.81],[16.4,14.51],[16.26,14.41],[18.17,11.91],[18.03,11.8],[18.12,11.7],[22.2,6.36],[22.14,6.32],[22.15,6.31],[21.38,5.73],[13.94,0.03],[13.94,0.04],[13.89,0.0],[10.52,4.39],[9.19,3.37],[6.33,7.11],[6.51,7.24],[4.77,9.52],[4.61,9.4],[4.59,9.38]]
CORE = [[14.98,17.17],[16.55,15.11],[15.14,14.04],[14.16,13.28],[12.58,15.33],[13.65,16.15]]

TH = math.atan2(6.31, 8.26)  # building axis angle
C, S = math.cos(TH), math.sin(TH)

def rot(p):
    x, y = p
    return (x*C + y*S, -x*S + y*C)

def unrot(p):
    u, v = p
    return (u*C - v*S, u*S + v*C)

poly = Polygon(OUT)
core = Polygon(CORE)
print("angle deg", math.degrees(TH))
print("plate area", poly.area, "perimeter", poly.length)
print("core area", core.area)
rp = [rot(p) for p in OUT]
print("rotated outline:")
for p in rp: print("  (%.2f, %.2f)" % p)
print("rotated core:", ["(%.2f, %.2f)" % rot(p) for p in CORE])

for f in (0.25, 0.3, 0.35, 0.39):
    inner = poly.buffer(-f, join_style=2)
    print("facade", f, "inner area", round(inner.area,2), "facade band", round(poly.area-inner.area,2))
