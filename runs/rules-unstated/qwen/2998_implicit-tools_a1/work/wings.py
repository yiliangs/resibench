import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, box
from shapely.ops import split, unary_union
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

data = json.load(open("input.json"))
outline = Polygon(data["outline"])
stair = Polygon(data["cores"][6]["polygon"])

# extend stair west edge (18.47,5.21)->(15.01,12.99) and east edge (20.93,6.05)->(17.45,13.83)
def extend(p, q, L=3.0):
    p, q = np.array(p), np.array(q)
    d = (q - p) / np.linalg.norm(q - p)
    return LineString([p - d * L, q + d * L])

west_line = extend([18.47, 5.21], [15.01, 12.99])
east_line = extend([20.93, 6.05], [17.45, 13.83])
parts = split(outline, west_line)
west = min(parts.geoms, key=lambda g: g.centroid.x)
rest = max(parts.geoms, key=lambda g: g.centroid.x)
parts2 = split(rest, east_line)
mid = min(parts2.geoms, key=lambda g: g.area)
east = max(parts2.geoms, key=lambda g: g.area)
print("west", west.area, "mid", mid.area, "east", east.area)
print("stair", stair.area)

# per-wing rotated frames
for name, ang, poly in [("west", math.atan2(5.99, 15.62), west), ("east", math.atan2(7.44, 14.81), east)]:
    c, s = math.cos(ang), math.sin(ang)
    R = np.array([[c, s], [-s, c]])
    rp = Polygon((R @ np.array(poly.exterior.coords).T).T)
    print(name, "angle", math.degrees(ang), "bounds", [round(v,2) for v in rp.bounds])
    print("  verts:", [(round(a,2), round(b,2)) for a,b in (R @ np.array(poly.exterior.coords).T).T])

fig, ax = plt.subplots(figsize=(16, 9))
for poly, col in [(west, "blue"), (east, "green"), (mid, "red")]:
    xx, yy = poly.exterior.xy
    ax.fill(xx, yy, color=col, alpha=0.2)
xx, yy = outline.exterior.xy
ax.plot(xx, yy, "k-")
ax.set_aspect("equal"); ax.grid(alpha=0.3)
plt.savefig("wings.png", dpi=110, bbox_inches="tight")
