import json, math
import numpy as np
from shapely.geometry import Polygon
from shapely import affinity
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

data = json.load(open("input.json"))
th = math.radians(23.509545244174493)
c, s = math.cos(th), math.sin(th)
R = np.array([[c, s], [-s, c]])  # world -> rotated (u along strip, v across)

def to_rot(pts):
    return (R @ np.array(pts).T).T

def to_world(pts):
    return (R.T @ np.array(pts).T).T

outline = Polygon(data["outline"])
ro = Polygon(to_rot(data["outline"]))
print("rotated outline bounds", ro.bounds)
print("rotated outline vertices:")
for p in to_rot(data["outline"]):
    print(f"  ({p[0]:.2f}, {p[1]:.2f})")
for i, cc in enumerate(data["cores"]):
    rp = to_rot(cc["polygon"])
    print(i, cc["type"], [(round(a, 2), round(b, 2)) for a, b in rp])

fig, ax = plt.subplots(figsize=(18, 6))
x, y = ro.exterior.xy
ax.plot(x, y, "k-", lw=2)
for i, cc in enumerate(data["cores"]):
    rp = Polygon(to_rot(cc["polygon"]))
    xx, yy = rp.exterior.xy
    col = "red" if cc["type"] == "staircase" else "orange"
    ax.fill(xx, yy, color=col, alpha=0.5)
    ax.text(rp.centroid.x, rp.centroid.y, str(i), ha="center")
ax.set_aspect("equal")
ax.grid(True, alpha=0.3)
ax.set_xticks(np.arange(0, 40, 1))
ax.set_yticks(np.arange(-2, 12, 0.5))
plt.savefig("rot.png", dpi=110, bbox_inches="tight")
