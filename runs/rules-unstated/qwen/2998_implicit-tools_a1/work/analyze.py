import json, math
import numpy as np
from shapely.geometry import Polygon, LineString
from shapely import affinity
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

data = json.load(open("input.json"))
outline = Polygon(data["outline"])
print("area", outline.area, "plate", data["plate_area"])

fig, ax = plt.subplots(figsize=(16, 10))
x, y = outline.exterior.xy
ax.plot(x, y, "k-", lw=2)
for i, c in enumerate(data["cores"]):
    p = c["polygon"]
    if isinstance(p, dict):
        poly = Polygon(p["exterior"], p.get("holes"))
    else:
        poly = Polygon(p)
    xx, yy = poly.exterior.xy
    col = "red" if c["type"] == "staircase" else "orange"
    ax.fill(xx, yy, color=col, alpha=0.5)
    cx, cy = poly.centroid.x, poly.centroid.y
    ax.text(cx, cy, f"{i}:{c['type']}\n{poly.area:.2f}m2", ha="center", fontsize=7)
    print(i, c["type"], round(poly.area, 3), list(poly.exterior.coords))
ax.set_aspect("equal")
ax.grid(True, alpha=0.3)
ax.set_xticks(np.arange(0, 40, 1))
ax.set_yticks(np.arange(0, 25, 1))
plt.savefig("floor.png", dpi=110, bbox_inches="tight")

# dominant direction: bottom edge from [6.53,0.66] to [35.15,13.11]
import math
th = math.atan2(13.11 - 0.66, 35.15 - 6.53)
print("bottom edge angle deg", math.degrees(th))
th2 = math.atan2(6.05 - 5.21, 20.93 - 18.47)
print("stair long angle deg", math.degrees(th2))
th3 = math.atan2(10.38 - 9.71, 13.16 - 11.66)
print("shaft8 angle deg", math.degrees(th3))
