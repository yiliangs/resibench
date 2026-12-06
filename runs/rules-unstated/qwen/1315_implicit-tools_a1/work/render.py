import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
d = json.load(open("/home/agent/work/input.json"))
L = json.load(open("/home/agent/work/layout.json"))
OUT = Polygon(d["outline"]); CORES = [Polygon(c["polygon"]) for c in d["cores"]]
fig, ax = plt.subplots(figsize=(16, 16))
x, y = OUT.exterior.xy; ax.plot(x, y, 'k-', lw=1.2)
for c in CORES:
    x, y = c.exterior.xy; ax.fill(x, y, '0.6')
for w in L["walls"]:
    p = w["path"]
    xs = [q[0] for q in p]; ys = [q[1] for q in p]
    ax.plot(xs, ys, '-', lw=max(0.6, w["thickness"] * 14),
            color=('red' if w["thickness"] == 0 else ('blue' if w["thickness"] >= 0.15 else 'green')))
for l in L["labels"]:
    ax.plot(l["at"][0], l["at"][1], 'k.', ms=3)
    ax.annotate(str(l.get("unit", "P")) + l["type"][:2], l["at"], fontsize=6)
for dr in L["doors"]:
    ax.plot(dr["at"][0], dr["at"][1], 'o', ms=4, mfc='none', mec='orange')
ax.set_aspect('equal'); ax.grid(True, lw=0.2)
plt.savefig("/home/agent/work/plan.png", dpi=130, bbox_inches='tight')
print("ok")
