import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from data import OUTLINE, CORES, PROG

P = Polygon(OUTLINE)
print("valid", P.is_valid, "area", P.area, "bounds", P.bounds)
for i, c in enumerate(CORES):
    poly = Polygon(c["polygon"])
    print(i, c["type"], round(poly.area, 2), poly.bounds, "inside", P.contains(poly))

fig, ax = plt.subplots(figsize=(22, 12))
xs, ys = P.exterior.xy
ax.plot(xs, ys, "-", color="k", lw=1.5)
for i, c in enumerate(CORES):
    poly = Polygon(c["polygon"])
    x, y = poly.exterior.xy
    col = {"staircase": "tab:red", "elevator": "tab:blue", "shaft": "tab:gray"}[c["type"]]
    ax.fill(x, y, color=col, alpha=0.5)
    cx, cy = poly.centroid.x, poly.centroid.y
    ax.text(cx, cy, str(i), fontsize=9, ha="center")
ax.set_xticks(np.arange(0, 54, 1))
ax.set_yticks(np.arange(0, 27, 1))
ax.grid(True, which="both", lw=0.3, alpha=0.6)
ax.set_aspect("equal")
fig.savefig("plate.png", dpi=110, bbox_inches="tight")
print("saved")
