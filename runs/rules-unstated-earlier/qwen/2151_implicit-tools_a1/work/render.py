import math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from raster import Canvas
from geom import OUTLINE_L, CORES_L

SCALE = 34
PAD = 1.0

def make_transform(bounds=None):
    minx, miny, maxx, maxy = bounds or OUTLINE_L.bounds
    minx -= PAD; miny -= PAD; maxx += PAD; maxy += PAD
    W = int((maxx - minx) * SCALE); H = int((maxy - miny) * SCALE)
    def T(x, y):
        return ((x - minx) * SCALE, H - (y - miny) * SCALE)
    return T, W, H, (minx, miny, maxx, maxy)

def draw_geom(cv, T, g, fill=None, stroke=None, sw=1):
    if g.is_empty: return
    geoms = getattr(g, 'geoms', [g])
    for gg in geoms:
        if isinstance(gg, Polygon):
            rings = [[T(x, y) for x, y in r.coords] for r in [gg.exterior] + list(gg.interiors)]
            if fill: cv.ring(rings, fill)
            if stroke:
                for r in rings:
                    for i in range(len(r) - 1):
                        cv.line(r[i], r[i+1], stroke, sw)
        elif isinstance(gg, LineString):
            pts = [T(x, y) for x, y in gg.coords]
            if stroke:
                for i in range(len(pts) - 1):
                    cv.line(pts[i], pts[i+1], stroke, sw)
        elif isinstance(gg, Point):
            a, b = T(*gg.coords[0])
            cv.rect(a-2, b-2, a+3, b+3, stroke or (0,0,0))

def base(cv, T, W, H, bb):
    minx, miny, maxx, maxy = bb
    for gx in range(int(math.ceil(minx)), int(maxx) + 1):
        a, b = T(gx, miny); c, d = T(gx, maxy)
        cv.line((a, b), (c, d), (235, 235, 235), 1)
        cv.text(a + 2, b - 12, str(gx), (150, 150, 150), 2)
    for gy in range(int(math.ceil(miny)), int(maxy) + 1):
        a, b = T(minx, gy); c, d = T(maxx, gy)
        cv.line((a, b), (c, d), (235, 235, 235), 1)
        cv.text(a + 2, b - 12, str(gy), (150, 150, 150), 2)

if __name__ == '__main__':
    T, W, H, bb = make_transform()
    cv = Canvas(W, H)
    base(cv, T, W, H, bb)
    draw_geom(cv, T, OUTLINE_L, fill=(248, 248, 248), stroke=(0, 0, 0), sw=2)
    for i, (t, p) in enumerate(CORES_L):
        col = (200, 200, 200) if t == 'staircase' else (120, 120, 120)
        draw_geom(cv, T, p, fill=col, stroke=(0, 0, 0), sw=1)
        c = p.centroid
        a, b = T(c.x, c.y)
        cv.text(a - 6, b - 5, str(i), (200, 0, 0), 2)
    cv.save('/home/agent/work/base.png')
    print('ok', W, H)
