import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly
from shapely.geometry import Polygon, LineString, Point
from analyze import DATA, outline, to_local
import numpy as np

lay = json.load(open("/home/agent/work/layout.json"))
fig, ax = plt.subplots(figsize=(16, 7))
ox, oy = outline.exterior.xy
ax.fill(ox, oy, facecolor="#f5f5f5", edgecolor="black", lw=2)
for c in DATA["cores"]:
    p = Polygon(c["polygon"])
    x, y = p.exterior.xy
    ax.fill(x, y, facecolor="#bbbbbb", edgecolor="black", lw=1)
for w in lay["walls"]:
    pts = w["path"]; t = w["thickness"]
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    ax.plot(xs, ys, color="black", lw=max(t*28, 0.6), solid_capstyle="butt")
col = {"living":"#ffe9a8","kitchen":"#cfe8ff","bedroom":"#d8f0d0","bathroom":"#e6d8f5",
       "corridor":"#eeeeee","storeroom":"#f5d8c0","dining":"#fff0c0","balcony":"#c8e8e0"}
for l in lay["labels"]:
    x, y = l["at"]; t = l["type"]
    ax.add_patch(MPoly([[x,y]], closed=True))
    ax.scatter([x],[y], s=12, color="black", zorder=5)
    ax.text(x, y, t[:3]+(str(l["unit"]) if "unit" in l else ""), fontsize=6, ha="center", va="center",
            bbox=dict(boxstyle="round,pad=0.15", fc=col.get(t,"white"), ec="none", alpha=0.85))
for d in lay["doors"]:
    x, y = d["at"]
    ax.scatter([x],[y], s=22, marker="s", color="red" if d["kind"]=="entrance" else "orange", zorder=6)
ax.set_aspect("equal"); ax.autoscale()
ax.set_title("floor 6054")
plt.tight_layout()
plt.savefig("/home/agent/work/plan.png", dpi=130)
print("saved plan.png")
