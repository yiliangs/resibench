import json, math, zlib, struct, sys
import numpy as np
from shapely.geometry import Polygon, LineString, box
from shapely.ops import unary_union
import shapely

SC = 19
W, H = 1120, 660
OX, OY = 20, 20

def to_px(p):
    return (p[0]*SC + OX, H - p[1]*SC - OY)

def write_png(path, img):
    h, w, _ = img.shape
    raw = b''.join(b'\x00' + img[y].tobytes() for y in range(h))
    def chunk(tag, data):
        c = struct.pack('>I', len(data)) + tag + data
        return c + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)
    png = b'\x89PNG\r\n\x1a\n'
    png += chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0))
    png += chunk(b'IDAT', zlib.compress(raw, 6))
    png += chunk(b'IEND', b'')
    open(path, 'wb').write(png)

FONT = {
 '0':["111","101","101","101","111"],'1':["010","110","010","010","111"],
 '2':["111","001","111","100","111"],'3':["111","001","111","001","111"],
 '4':["101","101","111","001","001"],'5':["111","100","111","001","111"],
 '6':["111","100","111","101","111"],'7':["111","001","010","010","010"],
 '8':["111","101","111","101","111"],'9':["111","101","111","001","111"],
 '-':["000","000","111","000","000"],'.':["000","000","000","000","010"],
 'u':["101","101","101","101","111"],'v':["101","101","101","101","010"],
 'L':["100","100","100","100","111"],'K':["101","101","110","101","101"],
 'B':["110","101","110","101","110"],'T':["111","010","010","010","010"],
 'S':["111","100","111","001","111"],'C':["111","100","100","100","111"],
 'D':["110","101","101","101","110"],'E':["111","100","110","100","111"],
}

def draw_text(img, x, y, s, color, scale=2):
    x = int(x); y = int(y)
    for ch in s:
        g = FONT.get(ch)
        if g:
            for r, row in enumerate(g):
                for c, v in enumerate(row):
                    if v == '1':
                        yy = y + r*scale; xx = x + c*scale
                        if 0 <= yy < H-scale and 0 <= xx < W-scale:
                            img[yy:yy+scale, xx:xx+scale] = color
        x += 4*scale

def fill_poly(img, poly, color):
    minx, miny, maxx, maxy = poly.bounds
    x0 = max(0, int(minx*SC + OX) - 2); x1 = min(W, int(maxx*SC + OX) + 3)
    y0 = max(0, int(H - maxy*SC - OY) - 2); y1 = min(H, int(H - miny*SC - OY) + 3)
    xs = (np.arange(x0, x1) + 0.5 - OX) / SC
    ys = (H - (np.arange(y0, y1) + 0.5) - OY) / SC
    X, Y = np.meshgrid(xs, ys)
    mask = shapely.contains_xy(poly, X.ravel(), Y.ravel()).reshape(X.shape)
    img[y0:y1, x0:x1][mask] = color

def draw_line(img, a, b, color, w=1):
    n = int(max(abs(b[0]-a[0]), abs(b[1]-a[1])) * SC * 2) + 1
    for t in np.linspace(0, 1, n):
        x = a[0] + (b[0]-a[0])*t; y = a[1] + (b[1]-a[1])*t
        px, py = to_px((x, y))
        for dx in range(-w//2, w//2+1):
            for dy in range(-w//2, w//2+1):
                xx, yy = int(px)+dx, int(py)+dy
                if 0 <= xx < W and 0 <= yy < H:
                    img[yy, xx] = color

def main():
    data = json.load(open('/home/agent/work/input.json'))
    outline = Polygon(data['outline'])
    img = np.full((H, W, 3), 255, np.uint8)
    fill_poly(img, outline, (235, 235, 235))
    ang = math.radians(33.3); c, s = math.cos(ang), math.sin(ang)
    def inv(u, v): return (u*c - v*s, u*s + v*c)
    for u in range(12, 52, 2):
        draw_line(img, inv(u, -26), inv(u, 20), (200, 200, 255))
        p = to_px(inv(u, 19.3)); draw_text(img, p[0], p[1], str(u), (0, 0, 200), 1)
    for v in range(-24, 20, 2):
        draw_line(img, inv(11, v), inv(52, v), (200, 200, 255))
        p = to_px(inv(11.3, v)); draw_text(img, p[0], p[1], str(v), (0, 0, 200), 1)
    cols = {'staircase': (255, 150, 150), 'elevator': (150, 150, 255), 'shaft': (150, 230, 150)}
    for core in data['cores']:
        fill_poly(img, Polygon(core['polygon']), cols[core['type']])
    # outline border
    pts = data['outline']
    for i in range(len(pts)):
        draw_line(img, pts[i], pts[(i+1) % len(pts)], (0, 0, 0), 2)
    if len(sys.argv) > 1:
        lay = json.load(open(sys.argv[1]))
        fac = lay['facade']
        inner = outline.buffer(-fac, join_style=2)
        fill_poly(img, outline.difference(inner), (120, 120, 120))
        unit_cols = [(255,230,180),(180,230,255),(220,255,180),(255,200,220),(230,200,255),(255,255,170),(200,255,230)]
        walls = []
        for w in lay['walls']:
            if w['thickness'] > 0:
                walls.append(LineString(w['path']).buffer(w['thickness']/2, cap_style=2, join_style=2))
        wu = unary_union(walls) if walls else Polygon()
        for lb in lay['labels']:
            pass
        fill_poly(img, wu, (60, 60, 60))
        for d in lay['doors']:
            px, py = to_px(d['at'])
            img[int(py)-3:int(py)+4, int(px)-3:int(px)+4] = (255, 0, 0) if d['kind']=='entrance' else (0, 160, 0)
        for lb in lay['labels']:
            px, py = to_px(lb['at'])
            t = lb['type'][0].upper()
            u = lb.get('unit', -1)
            col = (0,0,0) if u < 0 else (150, 60, 0)
            draw_text(img, px-4, py-6, t + (str(u) if u >= 0 else ''), col, 2)
    write_png(sys.argv[2] if len(sys.argv) > 2 else '/home/agent/work/floor.png', img)
    print('rendered')

if __name__ == '__main__':
    main()
