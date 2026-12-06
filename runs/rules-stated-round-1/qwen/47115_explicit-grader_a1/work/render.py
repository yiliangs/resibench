import numpy as np, zlib, struct, math
from shapely.geometry import Polygon, MultiPolygon, LineString, box
from shapely.ops import unary_union

def write_png(path, arr):
    # arr HxWx3 uint8
    H, W, _ = arr.shape
    raw = b''.join(b'\x00' + arr[y].tobytes() for y in range(H))
    def chunk(typ, data):
        c = struct.pack('>I', len(data)) + typ + data
        return c + struct.pack('>I', zlib.crc32(typ + data) & 0xffffffff)
    sig = b'\x89PNG\r\n\x1a\n'
    ihdr = struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0)
    with open(path, 'wb') as f:
        f.write(sig + chunk(b'IHDR', ihdr) + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b''))

def fill_geom(arr, geom, color, bounds, scale, ox=0.0, oy=0.0):
    H, W, _ = arr.shape
    x0, y0, x1, y1 = bounds
    if geom.is_empty:
        return
    polys = list(geom.geoms) if isinstance(geom, MultiPolygon) else [geom]
    for poly in polys:
        if not isinstance(poly, Polygon):
            continue
        rings = [poly.exterior] + list(poly.interiors)
        # scanline over pixel rows
        minx, miny, maxx, maxy = poly.bounds
        py0 = max(0, int((miny - y0) * scale) - 1)
        py1 = min(H - 1, int((maxy - y0) * scale) + 1)
        # precompute edges in pixel coords (y flipped)
        edges = []
        for ring in rings:
            cs = list(ring.coords)
            for i in range(len(cs) - 1):
                ax, ay = cs[i]; bx, by = cs[i+1]
                px_a = (ax - x0) * scale; py_a = H - (ay - y0) * scale
                px_b = (bx - x0) * scale; py_b = H - (by - y0) * scale
                if py_a == py_b:
                    continue
                edges.append((px_a, py_a, px_b, py_b))
        for py in range(py0, py1 + 1):
            yc = py + 0.5
            xs = []
            for px_a, py_a, px_b, py_b in edges:
                if (py_a <= yc < py_b) or (py_b <= yc < py_a):
                    t = (yc - py_a) / (py_b - py_a)
                    xs.append(px_a + t * (px_b - px_a))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                a = max(0, int(math.ceil(xs[k])))
                b = min(W - 1, int(math.floor(xs[k+1])))
                if b >= a:
                    arr[py, a:b+1] = color

def render(path, layers, bounds, scale=14, bg=(255,255,255)):
    x0, y0, x1, y1 = bounds
    W = int((x1 - x0) * scale) + 1
    H = int((y1 - y0) * scale) + 1
    arr = np.empty((H, W, 3), dtype=np.uint8)
    arr[:] = bg
    for geom, color in layers:
        fill_geom(arr, geom, color, bounds, scale)
    write_png(path, arr)
    return path
