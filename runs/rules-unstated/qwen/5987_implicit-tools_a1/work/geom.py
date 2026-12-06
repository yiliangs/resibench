import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import polygonize, unary_union
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

DATA = json.load(open("/home/agent/work/input.json"))
OUT = Polygon(DATA["outline"])
CORES = [Polygon(c["polygon"]) if isinstance(c["polygon"], list) else Polygon(c["polygon"]["exterior"], c["polygon"]["holes"]) for c in DATA["cores"]]

def plot(fname, walls=None, labels=None, doors=None, facade=0.3):
    fig, ax = plt.subplots(figsize=(11, 14))
    x, y = OUT.exterior.xy
    ax.plot(x, y, "k-", lw=2)
    inner = OUT.buffer(-facade)
    if inner.geom_type == "MultiPolygon":
        for g in inner.geoms:
            x, y = g.exterior.xy; ax.plot(x, y, color="0.6", lw=1)
    else:
        x, y = inner.exterior.xy; ax.plot(x, y, color="0.6", lw=1)
    for c, col in zip(CORES, ["red", "orange", "orange", "red"]):
        x, y = c.exterior.xy
        ax.fill(x, y, color=col, alpha=0.5)
        ax.text(c.centroid.x, c.centroid.y, "core", fontsize=7, ha="center")
    if walls:
        for w in walls:
            ls = LineString(w["path"])
            t = w["thickness"]
            if t > 0:
                b = ls.buffer(t/2, cap_style=2)
                x, y = b.exterior.xy; ax.fill(x, y, color="0.2")
            else:
                x, y = ls.xy; ax.plot(x, y, "b--", lw=0.8)
    if labels:
        for l in labels:
            ax.text(l["at"][0], l["at"][1], l["type"][:4]+str(l.get("unit","")), fontsize=6, ha="center", color="green")
    if doors:
        for d in doors:
            ax.plot(d["at"][0], d["at"][1], "c^", ms=4)
    ax.set_xticks(range(0, 34, 2)); ax.set_yticks(range(0, 44, 2))
    ax.grid(True, lw=0.3, alpha=0.5)
    ax.set_aspect("equal")
    fig.savefig(fname, dpi=110, bbox_inches="tight")
    plt.close(fig)

if __name__ == "__main__":
    print("plate area", OUT.area)
    print("core areas", [round(c.area,2) for c in CORES], "sum", round(sum(c.area for c in CORES),2))
    print("bounds", OUT.bounds)
    plot("/home/agent/work/plate.png")
