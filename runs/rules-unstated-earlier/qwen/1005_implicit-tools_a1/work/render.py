import zlib, struct, math
import numpy as np
import shapely
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from geom import OUTLINE, CORES, wall_band_real, label_spaces, door_cut, DATA

FONT = {
 '0':["01110","10001","10011","10101","11001","10001","01110"],
 '1':["00100","01100","00100","00100","00100","00100","01110"],
 '2':["01110","10001","00001","00110","01000","10000","11111"],
 '3':["11110","00001","00001","01110","00001","00001","11110"],
 '4':["00010","00110","01010","10010","11111","00010","00010"],
 '5':["11111","10000","11110","00001","00001","10001","01110"],
 '6':["00110","01000","10000","11110","10001","10001","01110"],
 '7':["11111","00001","00010","00100","01000","01000","01000"],
 '8':["01110","10001","10001","01110","10001","10001","01110"],
 '9':["01110","10001","10001","01111","00001","00010","01100"],
 '.':["00000","00000","00000","00000","00000","00000","00100"],
 'u':["00000","00000","10001","10001","10001","10011","01101"],
 'L':["10000","10000","10000","10000","10000","10000","11111"],
 'K':["10001","10010","10100","11000","10100","10010","10001"],
 'B':["11110","10001","10001","11110","10001","10001","11110"],
 'T':["11111","00100","00100","00100","00100","00100","00100"],
 'C':["01110","10001","10000","10000","10000","10001","01110"],
 'S':["01111","10000","10000","01110","00001","00001","11110"],
 'D':["11110","10001","10001","10001","10001","10001","11110"],
 'X':["10001","10001","01010","00100","01010","10001","10001"],
 '-':["00000","00000","00000","11111","00000","00000","00000"],
 ' ':["00000"]*7,
}

def write_png(fname, img):
    h, w, _ = img.shape
    raw = b"".join(b"\x00" + img[y].tobytes() for y in range(h))
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(raw, 6))
    png += chunk(b"IEND", b"")
    open(fname, "wb").write(png)

class Canvas:
    def __init__(self, W=1100, H=850, pad=25):
        self.W, self.H = W, H
        minx, miny, maxx, maxy = OUTLINE.bounds
        self.sc = min((W-2*pad)/(maxx-minx), (H-2*pad)/(maxy-miny))
        self.ox, self.oy = pad - minx*self.sc, H - pad + miny*self.sc
        xs = (np.arange(W)+0.5 - self.ox)/self.sc
        ys = (self.oy - (np.arange(H)+0.5))/self.sc
        self.X, self.Y = np.meshgrid(xs, ys)
        self.img = np.full((H, W, 3), 255, np.uint8)
    def T(self, x, y):
        return (self.ox + x*self.sc, self.oy - y*self.sc)
    def fill(self, geom, color):
        if geom.is_empty: return
        gs = geom.geoms if hasattr(geom, "geoms") else [geom]
        for g in gs:
            if not isinstance(g, Polygon): continue
            m = shapely.contains_xy(g, self.X, self.Y)
            for r in g.interiors:
                m &= ~shapely.contains_xy(Polygon(r), self.X, self.Y)
            self.img[m] = color
    def line(self, pts, color, width_px):
        ls = LineString(pts)
        b = ls.buffer(width_px/2/self.sc, cap_style=2, join_style=2)
        self.fill(b, color)
    def text(self, x, y, s, color=(0,0,0), scale=1):
        px, py = self.T(x, y)
        px, py = int(px), int(py)
        cx = px
        for ch in s:
            g = FONT.get(ch, FONT[' '])
            for ry, row in enumerate(g):
                for rx, v in enumerate(row):
                    if v == '1':
                        y0 = py + ry*scale; x0 = cx + rx*scale
                        self.img[max(0,y0):y0+scale, max(0,x0):x0+scale] = color
            cx += 6*scale
    def save(self, fname):
        write_png(fname, self.img)

COLORS = {"living":(255,233,168),"kitchen":(255,208,160),"dining":(255,224,192),
          "bedroom":(200,230,201),"bathroom":(187,222,251),"corridor":(225,190,231),
          "storeroom":(215,204,200),"balcony":(248,187,208)}
SHORT = {"living":"L","kitchen":"K","dining":"D","bedroom":"B","bathroom":"T","corridor":"C","storeroom":"S","balcony":"X"}

def render(layout, fname="plan.png", show_unlabeled=True):
    c = Canvas()
    c.fill(OUTLINE, (238,238,238))
    inner = OUTLINE.buffer(-layout["facade"], join_style=2)
    c.fill(OUTLINE.difference(inner), (60,60,60))
    for core in CORES:
        c.fill(core, (150,150,150))
    labs, polys = label_spaces(layout)
    labeled = set()
    for lab, g in labs:
        if g is not None:
            labeled.add(id(g))
            col = COLORS.get(lab["type"], (255,255,255))
            if lab.get("unit") is None: col = (206,147,216)
            c.fill(g, col)
    if show_unlabeled:
        for g in polys:
            if id(g) not in labeled:
                c.fill(g, (255,120,120))
    for w in layout["walls"]:
        t = w["thickness"]
        if t > 0:
            c.fill(wall_band_real(w), (0,0,0))
        else:
            c.line(w["path"], (0,160,0), 1.2)
    for d in layout["doors"]:
        c.fill(door_cut(d, layout), (255,255,255))
        px, py = c.T(*d["at"])
        col = (255,0,0) if d["kind"]=="entrance" else (200,80,0)
        y0,x0 = int(py)-2, int(px)-2
        c.img[max(0,y0):y0+5, max(0,x0):x0+5] = col
    for lab, g in labs:
        u = lab.get("unit")
        s = SHORT.get(lab["type"],"?") + (str(u) if u is not None else "")
        area = f"{g.area:.1f}" if g is not None else "MISS"
        c.text(lab["at"][0]-0.45, lab["at"][1]-0.15, s, scale=2)
        c.text(lab["at"][0]-0.45, lab["at"][1]+0.35, area, scale=1)
    c.save(fname)
    return labs, polys

if __name__ == "__main__":
    import json, sys
    layout = json.load(open(sys.argv[1] if len(sys.argv)>1 else "layout.json"))
    labs, polys = render(layout, sys.argv[2] if len(sys.argv)>2 else "plan.png")
    tot = {}
    for lab, g in labs:
        u = lab.get("unit")
        a = g.area if g is not None else 0
        print(lab["type"], "unit", u, round(a,2), "OK" if g is not None else "MISSED")
        if u is not None: tot[u] = tot.get(u,0)+a
    print("unit totals:", {k: round(v,2) for k,v in sorted(tot.items())})
    labeled_areas = sum(g.area for lab,g in labs if g is not None)
    print("unlabeled leftover:", round(sum(g.area for g in polys)-labeled_areas,2))
