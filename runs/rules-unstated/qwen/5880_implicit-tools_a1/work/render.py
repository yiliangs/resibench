import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly
from shapely.geometry import LineString
from shapely.ops import unary_union
from eval import outline, core

lay=json.load(open("layout.json"))
fig,ax=plt.subplots(figsize=(14,9))
ax.add_patch(MPoly(list(outline.exterior.coords),closed=True,fc="#dddddd",ec="black",lw=2))
interior=outline.buffer(-lay["facade"],join_style=2)
ax.add_patch(MPoly(list(interior.exterior.coords),closed=True,fc="white",ec="none"))
ax.add_patch(MPoly(list(core.exterior.coords),closed=True,fc="#888888",ec="black"))
for w in lay["walls"]:
    if w["thickness"]>0:
        b=LineString(w["path"]).buffer(w["thickness"]/2,cap_style=2,join_style=2)
        for g in (b.geoms if b.geom_type=='MultiPolygon' else [b]):
            ax.add_patch(MPoly(list(g.exterior.coords),closed=True,fc="black",ec="none"))
    else:
        xs,ys=zip(*w["path"]); ax.plot(xs,ys,"k--",lw=0.8)
cols={"living":"#cfe8cf","kitchen":"#f7e8b0","bedroom":"#cfe0f7","bathroom":"#e8d0f0","corridor":"#f0f0f0","storeroom":"#e0d8c8"}
for lab in lay["labels"]:
    c=cols.get(lab["type"],"#ffffff")
    ax.plot(*lab["at"],"o",ms=3,color="red")
    ax.annotate(lab["type"]+(" u"+str(lab["unit"]) if "unit" in lab else " pub"),lab["at"],fontsize=6,ha="center")
for dr in lay["doors"]:
    ax.plot(*dr["at"],"s",ms=4,color="blue")
ax.set_xlim(-0.5,18.8); ax.set_ylim(-0.5,11.6); ax.set_aspect("equal")
plt.tight_layout(); plt.savefig("layout.png",dpi=110)
print("saved")
