import zlib, struct, math
import numpy as np
from shapely.geometry import Point


def write_png(path, arr):
    h, w, _ = arr.shape
    raw = b''.join(b'\x00' + arr[y].tobytes() for y in range(h))
    def chunk(tag, data):
        c = struct.pack('>I', len(data)) + tag + data
        return c + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)
    png = b'\x89PNG\r\n\x1a\n'
    png += chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0))
    png += chunk(b'IDAT', zlib.compress(raw, 9))
    png += chunk(b'IEND', b'')
    open(path, 'wb').write(png)


def raster(polys, colors, bounds, scale=20, bg=(255, 255, 255)):
    minx, miny, maxx, maxy = bounds
    W = int(math.ceil((maxx - minx) * scale)) + 40
    H = int(math.ceil((maxy - miny) * scale)) + 40
    img = np.zeros((H, W, 3), dtype=np.uint8)
    img[:, :] = bg

    def T(x, y):
        return (x - minx) * scale + 20, H - ((y - miny) * scale + 20)

    def fill(coords, col):
        pts = np.array([T(x, y) for x, y in coords])
        ys = pts[:, 1]
        y0 = max(0, int(np.floor(ys.min())))
        y1 = min(H - 1, int(np.ceil(ys.max())))
        n = len(pts)
        for py in range(y0, y1 + 1):
            yc = py + 0.5
            xs = []
            for i in range(n):
                ax, ay = pts[i]
                bx, by = pts[(i + 1) % n]
                if (ay <= yc < by) or (by <= yc < ay):
                    xs.append(ax + (yc - ay) * (bx - ax) / (by - ay))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                a = max(0, int(math.ceil(xs[k] - 0.5)))
                b = min(W - 1, int(math.floor(xs[k + 1] - 0.5)))
                if b >= a:
                    img[py, a:b + 1] = col

    def line(coords, col, wid=1):
        pts = [T(x, y) for x, y in coords]
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            n = int(max(abs(bx - ax), abs(by - ay))) + 1
            for t in np.linspace(0, 1, n * 2):
                x = ax + (bx - ax) * t
                y = ay + (by - ay) * t
                xi, yi = int(round(x)), int(round(y))
                for dx in range(-(wid // 2), wid // 2 + 1):
                    for dy in range(-(wid // 2), wid // 2 + 1):
                        if 0 <= yi + dy < H and 0 <= xi + dx < W:
                            img[yi + dy, xi + dx] = col

    for p, c in zip(polys, colors):
        fill(p, c)
    return img, T, line, H, W


COL = {'living': (255, 205, 130), 'kitchen': (255, 235, 150), 'dining': (255, 220, 180),
       'bedroom': (170, 205, 255), 'bathroom': (150, 225, 215), 'corridor': (225, 225, 225),
       'storeroom': (215, 195, 165), 'balcony': (200, 240, 180)}
UNIT_TINT = [(0, 0, 0), (0, 25, 0), (0, 0, 25), (25, 0, 25)]


def render(layout, fs, assigned, path, scale=20):
    import floor
    minx, miny, maxx, maxy = floor.OUTLINE.bounds
    polys = [list(floor.OUTLINE.exterior.coords)]
    cols = [(235, 235, 235)]
    inner = floor.usable(layout['facade'])
    for g in ([inner] if inner.geom_type == 'Polygon' else inner.geoms):
        polys.append(list(g.exterior.coords))
        cols.append((255, 255, 255))
    for i, f in enumerate(fs):
        l = assigned.get(i)
        if l is None:
            c = (250, 200, 200)
        else:
            c = COL.get(l['type'], (230, 230, 230))
            u = l.get('unit')
            if u is None:
                c = (190, 190, 190)
            else:
                t = UNIT_TINT[u % 4]
                c = tuple(min(255, v + d) for v, d in zip(c, t))
        polys.append(list(f.exterior.coords))
        cols.append(c)
    for w in layout['walls']:
        if w['thickness'] > 0:
            b = floor.wall_band(w)
            for g in ([b] if b.geom_type == 'Polygon' else b.geoms):
                polys.append(list(g.exterior.coords))
                cols.append((40, 40, 40))
    for c in floor.CORES:
        polys.append(list(c.exterior.coords))
        cols.append((120, 120, 120))
    img, T, line, H, W = raster(polys, cols, floor.OUTLINE.bounds, scale)
    for w in layout['walls']:
        if w['thickness'] <= 0:
            line(w['path'], (60, 160, 60), 1)
    for gx in range(0, int(maxx) + 1, 5):
        line([(gx, miny), (gx, maxy)], (150, 200, 230), 1)
    for gy in range(0, int(maxy) + 1, 5):
        line([(minx, gy), (maxx, gy)], (150, 200, 230), 1)
    for d in layout['doors']:
        x, y = T(*d['at'])
        col = (220, 0, 0) if d['kind'] == 'entrance' else (0, 90, 220)
        xi, yi = int(round(x)), int(round(y))
        img[max(0, yi - 3):yi + 4, max(0, xi - 3):xi + 4] = col
    write_png(path, img)


def asciimap(layout, fs, assigned, step=0.4):
    import floor
    minx, miny, maxx, maxy = floor.OUTLINE.bounds
    keys = {}
    chars = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'
    rows = []
    ny = int((maxy - miny) / step) + 1
    nx = int((maxx - minx) / step) + 1
    grid = [[' '] * nx for _ in range(ny)]
    for i, f in enumerate(fs):
        l = assigned.get(i)
        if l is None:
            ch = '.'
        else:
            u = l.get('unit')
            t = l['type']
            base = {'living': 'L', 'kitchen': 'K', 'dining': 'D', 'bedroom': 'B',
                    'bathroom': 'T', 'corridor': 'c', 'storeroom': 's', 'balcony': 'y'}[t]
            ch = base if u is None else (base.lower() if False else base)
            if u is not None:
                ch = base if t not in ('bedroom',) else 'B'
            key = (t, u)
            if key not in keys:
                keys[key] = chars[len(keys)]
            ch = keys[key]
        from shapely.prepared import prep
        pf = prep(f)
        for iy in range(ny):
            y = maxy - iy * step
            if not (f.bounds[1] <= y <= f.bounds[3]):
                continue
            for ix in range(nx):
                x = minx + ix * step
                if not (f.bounds[0] <= x <= f.bounds[2]):
                    continue
                if pf.contains(Point(x, y)):
                    grid[iy][ix] = ch
    hdr = '    ' + ''.join(str(int((minx + i * step) // 5) % 10) if abs((minx + i * step) % 5) < step / 2 else ' ' for i in range(nx))
    out = [hdr]
    for iy, r in enumerate(grid):
        y = maxy - iy * step
        out.append('%4.0f' % y + ''.join(r))
    out.append('legend: ' + '  '.join('%s=%s%s' % (v, k[0], '' if k[1] is None else k[1]) for k, v in keys.items()))
    return '\n'.join(out)
