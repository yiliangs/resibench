import json, math
import numpy as np
from shapely.geometry import Polygon
from shapely.ops import unary_union

data = json.load(open("input.json"))
outline = Polygon(data["outline"])
aw = math.atan2(5.99, 15.62)
ae = math.atan2(7.44, 14.81)
def frame(ang):
    c, s = math.cos(ang), math.sin(ang)
    return np.array([[c, s], [-s, c]])
Rw, Re = frame(aw), frame(ae)
for i, cc in enumerate(data["cores"]):
    pts = np.array(cc["polygon"])
    w = (Rw @ pts.T).T
    e = (Re @ pts.T).T
    print(i, cc["type"])
    print("  W:", [(round(a,2), round(b,2)) for a,b in w])
    print("  E:", [(round(a,2), round(b,2)) for a,b in e])
for f in (0.3, 0.4, 0.45):
    inner = outline.buffer(-f)
    print("facade", f, "inner area", round(inner.area,2))
cores = unary_union([Polygon(c["polygon"]) for c in data["cores"]])
print("cores total", cores.area)
