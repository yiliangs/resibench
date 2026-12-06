import json, math
import numpy as np
from shapely.geometry import Polygon, shape
from shapely import affinity
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

d = json.load(open("/home/agent/work/input.json"))
out = Polygon(d["outline"])
print("outline area", out.area, "valid", out.is_valid)
cores = [Polygon(c["polygon"]) for c in d["cores"]]
for i,c in enumerate(cores):
    print("core", i, d["cores"][i]["type"], "area", round(c.area,2), "bounds", [round(v,2) for v in c.bounds])
print("perimeter", out.length)

# find rotation: try angles, measure how axis-aligned long edges become
best=None
for deg in np.arange(1.5, 3.5, 0.05):
    r = affinity.rotate(out, -deg, origin=(0,0))
    # sum of |dx|+|dy| weighted... use min of (|dx|,|dy|) per edge length
    coords = np.array(r.exterior.coords)
    seg = np.diff(coords, axis=0)
    L = np.hypot(seg[:,0], seg[:,1])
    mis = np.minimum(np.abs(seg[:,0]), np.abs(seg[:,1]))
    score = np.sum(mis)  # lower = more axis aligned
    if best is None or score < best[0]:
        best = (score, deg)
print("best rotation deg", best)
deg = best[1]
rot = affinity.rotate(out, -deg, origin=(0,0))
print("rot bounds", [round(v,2) for v in rot.bounds])
rc = [affinity.rotate(c, -deg, origin=(0,0)) for c in cores]
for i,c in enumerate(rc):
    print("rot core", i, "bounds", [round(v,2) for v in c.bounds], "area", round(c.area,2))

fig, ax = plt.subplots(figsize=(14,14))
x,y = rot.exterior.xy; ax.plot(x,y,'k-',lw=1)
for c in rc:
    x,y = c.exterior.xy; ax.fill(x,y,'gray')
ax.set_aspect('equal'); ax.grid(True, lw=0.3)
ax.set_xticks(np.arange(0,42,1)); ax.set_yticks(np.arange(0,40,1))
plt.savefig("/home/agent/work/rot.png", dpi=110, bbox_inches='tight')

fig, ax = plt.subplots(figsize=(14,14))
x,y = out.exterior.xy; ax.plot(x,y,'k-',lw=1)
for c in cores:
    x,y = c.exterior.xy; ax.fill(x,y,'gray')
ax.set_aspect('equal'); ax.grid(True, lw=0.3)
plt.savefig("/home/agent/work/orig.png", dpi=110, bbox_inches='tight')
