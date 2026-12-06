import zlib, struct, math
import numpy as np
import shapely
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union

ANG = math.radians(-34.5)
UX, UY = math.cos(ANG), math.sin(ANG)
VX, VY = -UY, UX
OX, OY = 14.2, -14.2


def to_local(p):
    return (p[0] * UX + p[1] * UY + OX, p[0] * VX + p[1] * VY + OY)


def to_global(p):
    x, y = p[0] - OX, p[1] - OY
    return (x * UX + y * VX, x * UY + y * VY)


def write_png(path, arr):
    h, w, _ = arr.shape
    raw = b''.join(b'\x00' + arr[y].tobytes() for y in range(h))
    def chunk(t, d):
        c = struct.pack('>I', len(d)) + t + d
        return c + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    png = b'\x89PNG\r\n\x1a\n'
    png += chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0))
    png += chunk(b'IDAT', zlib.compress(raw, 6))
    png += chunk(b'IEND', b'')
    open(path, 'wb').write(png)


def raster(polys_colors, bounds, scale=22, path='/home/agent/work/plan.png', bg=(255, 255, 255), grid=5):
    minx, miny, maxx, maxy = bounds
    W = int((maxx - minx) * scale) + 1
    H = int((maxy - miny) * scale) + 1
    img = np.zeros((H, W, 3), dtype=np.uint8)
    img[:] = bg
    xs = minx + (np.arange(W) + 0.5) / scale
    ys = maxy - (np.arange(H) + 0.5) / scale
    X, Y = np.meshgrid(xs, ys)
    fx, fy = X.ravel(), Y.ravel()
    if grid:
        gx = np.abs((fx / grid) - np.round(fx / grid)) * grid < 0.5 / scale
        gy = np.abs((fy / grid) - np.round(fy / grid)) * grid < 0.5 / scale
        m = (gx | gy).reshape(H, W)
        img[m] = (225, 225, 225)
    for poly, col in polys_colors:
        if poly.is_empty:
            continue
        geoms = list(poly.geoms) if hasattr(poly, 'geoms') else [poly]
        mask = np.zeros(fx.shape, dtype=bool)
        for g in geoms:
            if g.geom_type == 'Polygon':
                mask |= shapely.contains_xy(g, fx, fy)
            elif g.geom_type in ('LineString', 'LinearRing'):
                mask |= shapely.dwithin(g, shapely.points(fx, fy), 0.5 / scale)
        img[mask.reshape(H, W)] = col
    write_png(path, img)
    return path
