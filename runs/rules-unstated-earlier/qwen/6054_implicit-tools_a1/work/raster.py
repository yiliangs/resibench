import json, zlib, struct
import numpy as np
from shapely.geometry import Polygon, LineString
from analyze import DATA, outline, to_local

lay = json.load(open("/home/agent/work/layout.json"))
cells = json.load(open("/home/agent/work/cells.json"))
S = 24
def locpoly(pts): return Polygon([to_local(p) for p in pts])
outline_l = locpoly(DATA["outline"])
cores_l = [locpoly(c["polygon"]) for c in DATA["cores"]]
cells_l = [(c, locpoly(c["poly"])) for c in cells]
# local bounds
lo = [to_local(p) for p in DATA["outline"]]
minx = min(p[0] for p in lo)-0.3; maxx = max(p[0] for p in lo)+0.3
miny = min(p[1] for p in lo)-0.3; maxy = max(p[1] for p in lo)+0.3
W = int((maxx-minx)*S); H = int((maxy-miny)*S)
img = np.full((H, W, 3), 255, np.uint8)
def PX(x, y): return (x-minx)*S, (maxy-y)*S   # y flip
col = {"living":(255,233,168),"kitchen":(207,232,255),"bedroom":(216,240,208),
       "bathroom":(230,216,245),"corridor":(238,238,238),"storeroom":(245,216,192),
       "dining":(255,240,192),"balcony":(200,232,224)}
def fill(poly, rgb):
    pts = [PX(x, y) for x, y in poly.exterior.coords]
    ys = [p[1] for p in pts]
    y0, y1 = max(0, int(min(ys))), min(H-1, int(max(ys)))
    for yy in range(y0, y1+1):
        cy = yy+0.5; xs = []
        n = len(pts)
        for i in range(n):
            x1, y1_ = pts[i]; x2, y2_ = pts[(i+1) % n]
            if (y1_ <= cy < y2_) or (y2_ <= cy < y1_):
                xs.append(x1 + (cy-y1_)*(x2-x1)/(y2_-y1_))
        xs.sort()
        for k in range(0, len(xs)-1, 2):
            a, b = int(xs[k]), int(xs[k+1])
            img[yy, max(0, a):min(W, b+1)] = rgb
# facade band first, then interior on top
fill(outline_l, (60, 60, 60))
fill(outline_l.buffer(-lay["facade"], join_style=2), (250, 250, 250))
for c, cp in cells_l:
    fill(cp, col.get(c["type"], (255, 255, 255)))
for cp in cores_l:
    fill(cp, (150, 150, 150))
# walls
for w in lay["walls"]:
    if w["thickness"] <= 0:
        continue
    loc = [to_local(p) for p in w["path"]]
    bp = LineString(loc).buffer(w["thickness"]/2, cap_style=2, join_style=2)
    for p in (bp.geoms if bp.geom_type == "MultiPolygon" else [bp]):
        fill(p, (20, 20, 20))
# zero walls dashed gray
for w in lay["walls"]:
    if w["thickness"] == 0:
        loc = [to_local(p) for p in w["path"]]
        bp = LineString(loc).buffer(0.02, cap_style=2)
        fill(bp, (120, 120, 120))
# doors
for d in lay["doors"]:
    x, y = to_local(d["at"]); px, py = PX(x, y)
    c = (220, 40, 40) if d["kind"] == "entrance" else (240, 150, 40)
    img[int(py)-2:int(py)+3, int(px)-2:int(px)+3] = c
# labels text as small dots
for l in lay["labels"]:
    x, y = to_local(l["at"]); px, py = PX(x, y)
    img[int(py)-1:int(py)+2, int(px)-1:int(px)+2] = (0, 0, 0)

def png(path, a):
    h, w, _ = a.shape
    raw = b"".join(b"\x00"+a[y].tobytes() for y in range(h))
    def chunk(t, d):
        return struct.pack(">I", len(d))+t+d+struct.pack(">I", zlib.crc32(t+d) & 0xffffffff)
    sig = b"\x89PNG\r\n\x1a\n"
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    open(path, "wb").write(sig+chunk(b"IHDR", ihdr)+chunk(b"IDAT", zlib.compress(raw, 9))+chunk(b"IEND", b""))
png("/home/agent/work/plan_local.png", img)
print("saved plan_local.png", W, H)
