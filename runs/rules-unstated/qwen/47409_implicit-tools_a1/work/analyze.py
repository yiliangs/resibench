import json, numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

D = json.load(open("/home/agent/work/input.json"))
out = Polygon(D["outline"])
print("area", out.area, D["plate_area"])
print("bounds", out.bounds)
cores = []
for c in D["cores"]:
    p = c["polygon"]
    if isinstance(p, dict):
        poly = Polygon(p["exterior"], p["holes"])
    else:
        poly = Polygon(p)
    cores.append((c["type"], poly))
    print(c["type"], round(poly.area,2), poly.bounds)

fig, ax = plt.subplots(figsize=(14,16))
x,y = out.exterior.xy
ax.plot(x,y,'k-',lw=1)
for t,p in cores:
    x,y = p.exterior.xy
    ax.fill(x,y,alpha=0.4, label=t)
    cx,cy = p.centroid.x, p.centroid.y
    ax.text(cx,cy,t[:4],fontsize=7,ha='center')
ax.set_aspect('equal')
ax.grid(True, which='both', lw=0.3)
ax.set_xticks(np.arange(0,50,2)); ax.set_yticks(np.arange(0,56,2))
ax.tick_params(labelsize=6)
plt.savefig("/home/agent/work/plate.png", dpi=130, bbox_inches='tight')

# skeleton: medial-ish sampling of width
print("total core area", sum(p.area for _,p in cores))
