import json, math
import numpy as np
from shapely.geometry import Polygon
d = json.load(open("/home/agent/work/input.json"))
out = Polygon(d["outline"])
import shapely
cw = np.array(shapely.segmentize(out, 0.25).exterior.coords)
def frame(pts, deg, ox, oy):
    t = math.radians(deg); c,s = math.cos(t), math.sin(t)
    R = np.array([[c,s],[-s,c]])
    return (pts - [ox,oy]) @ R.T
W = frame(cw, 4.5, 2.6, 2.0)   # west frame: x right, y up along west wing
S = frame(cw, 2.4, 4.0, 2.0)   # south frame
print("WEST frame bounds", W.min(0).round(2), W.max(0).round(2))
print("SOUTH frame bounds", S.min(0).round(2), S.max(0).round(2))
# west wing: print x range at various y
for y in [3,6,9,12,15,18,21,24,27,30,33,34.5]:
    xs = W[(np.abs(W[:,1]-y)<0.6)]
    if len(xs): print("W y",y,"x", xs[:,0].min().round(2), xs[:,0].max().round(2))
for x in [8,10,12,14,16,18,20,22,24,26,28,30,32,34]:
    ys = S[(np.abs(S[:,0]-x)<0.6)]
    if len(ys): print("S x",x,"y", ys[:,1].min().round(2), ys[:,1].max().round(2))
cores = [Polygon(c["polygon"]) for c in d["cores"]]
for i,c in enumerate(cores):
    cc = np.array(c.exterior.coords)
    print("core",i,"W", frame(cc,4.5,2.6,2.0).min(0).round(2), frame(cc,4.5,2.6,2.0).max(0).round(2),
          "S", frame(cc,2.4,4.0,2.0).min(0).round(2), frame(cc,2.4,4.0,2.0).max(0).round(2))
