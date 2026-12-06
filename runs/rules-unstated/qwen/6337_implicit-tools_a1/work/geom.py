import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

DATA = json.loads(open("/home/agent/work/input.json").read())
OUTLINE = Polygon(DATA["outline"])
CORES = [Polygon(c["polygon"]) if isinstance(c["polygon"], list) else Polygon(c["polygon"]["exterior"], c["polygon"]["holes"]) for c in DATA["cores"]]

def plot(fname, layout=None):
    fig, ax = plt.subplots(figsize=(14, 18))
    xs, ys = OUTLINE.exterior.xy
    ax.plot(xs, ys, "k-", lw=2)
    for c in CORES:
        xs, ys = c.exterior.xy
        ax.fill(xs, ys, color="0.6")
        ax.plot(xs, ys, "k-", lw=1)
    if layout:
        for w in layout["walls"]:
            p = w["path"]
            xs = [q[0] for q in p]; ys = [q[1] for q in p]
            t = w["thickness"]
            if t == 0:
                ax.plot(xs, ys, "b--", lw=1)
            else:
                ls = LineString(p)
                band = ls.buffer(t/2, cap_style=2)
                xs, ys = band.exterior.xy
                ax.fill(xs, ys, color="0.2")
        for l in layout["labels"]:
            ax.plot(l["at"][0], l["at"][1], "r.", ms=4)
            ax.annotate(f'{l["type"][:4]}{l.get("unit","")}', l["at"], fontsize=7, color="r")
        for d in layout["doors"]:
            ax.plot(d["at"][0], d["at"][1], "go", ms=5, mfc="none")
    ax.set_aspect("equal")
    ax.grid(True, lw=0.3)
    ax.set_xticks(range(0, 35, 2)); ax.set_yticks(range(0, 40, 2))
    fig.savefig(fname, dpi=110, bbox_inches="tight")
    plt.close(fig)

if __name__ == "__main__":
    import sys
    layout = json.loads(open(sys.argv[1]).read()) if len(sys.argv) > 1 else None
    plot(sys.argv[2] if len(sys.argv) > 2 else "/home/agent/work/plate.png", layout)
    print("outline area", OUTLINE.area)
    for i, c in enumerate(CORES):
        print("core", i, DATA["cores"][i]["type"], round(c.area,2), c.bounds)
