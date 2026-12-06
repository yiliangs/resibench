import zlib, struct, json
import numpy as np
import shapely
from shapely.geometry import Point, LineString
from shapely.ops import unary_union
import geom

FONT = {
 '0':["01110","10001","10011","10101","11001","10001","01110"],
 '1':["00100","01100","00100","00100","00100","00100","01110"],
 '2':["01110","10001","00001","00010","00100","01000","11111"],
 '3':["11110","00001","00001","01110","00001","00001","11110"],
 '4':["00010","00110","01010","10010","11111","00010","00010"],
 '5':["11111","10000","11110","00001","00001","10001","01110"],
 '6':["00110","01000","10000","11110","10001","10001","01110"],
 '7':["11111","00001","00010","00100","01000","01000","01000"],
 '8':["01110","10001","10001","01110","10001","10001","01110"],
 '9':["01110","10001","10001","01111","00001","00010","01100"],
 'L':["10000","10000","10000","10000","10000","10000","11111"],
 'K':["10001","10010","10100","11000","10100","10010","10001"],
 'B':["11110","10001","10001","11110","10001","10001","11110"],
 'D':["11100","10010","10001","10001","10001","10010","11100"],
 'C':["01110","10001","10000","10000","10000","10001","01110"],
 'P':["11110","10001","10001","11110","10000","10000","10000"],
 'S':["01111","10000","10000","01110","00001","00001","11110"],
 'T':["11111","00100","00100","00100","00100","00100","00100"],
 'H':["10001","10001","10001","11111","10001","10001","10001"],
 'U':["10001","10001","10001","10001","10001","10001","01110"],
 '?':["01110","10001","00001","00010","00100","00000","00100"],
 '.':["00000","00000","00000","00000","00000","00110","00110"],
 '-':["00000","00000","00000","11111","00000","00000","00000"],
 ' ':["00000","00000","00000","00000","00000","00000","00000"],
}

def write_png(path, arr):
    h, w, _ = arr.shape
    raw = b''.join(b'\x00' + arr[y].tobytes() for y in range(h))
    def chunk(tag, data):
        c = struct.pack('>I', len(data)) + tag + data
        return c + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)
    png = b'\x89PNG\r\n\x1a\n'
    png += chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0))
    png += chunk(b'IDAT', zlib.compress(raw, 6))
    png += chunk(b'IEND', b'')
    open(path, 'wb').write(png)

class Canvas:
    def __init__(self, bounds, W=1000, H=1180, pad=1.0):
        minx, miny, maxx, maxy = bounds
        self.sc = min(W/(maxx-minx+2*pad), H/(maxy-miny+2*pad))
        self.minx, self.miny, self.pad = minx, miny, pad
        self.W, self.H = W, H
        self.arr = np.full((H, W, 3), 255, np.uint8)
        xs = (np.arange(W) + 0.5)/self.sc + minx - pad
        ys = maxy + pad - (np.arange(H) + 0.5)/self.sc
        self.X, self.Y = np.meshgrid(xs, ys)
    def paint(self, g, color):
        if g is None or g.is_empty: return
        mask = shapely.contains_xy(g, self.X, self.Y)
        self.arr[mask] = color
    def text(self, x, y, s, color=(0,0,0), scale=2):
        px = int((x - self.minx + self.pad)*self.sc)
        py = int(self.H - (y - self.miny + self.pad)*self.sc)
        cx = px + 4
        for ch in s:
            glyph = FONT.get(ch.upper(), FONT['?'])
            for r, row in enumerate(glyph):
                for c, v in enumerate(row):
                    if v == '1':
                        y0, y1 = py + r*scale, py + (r+1)*scale
                        x0, x1 = cx + c*scale, cx + (c+1)*scale
                        if 0 <= y0 < self.H and 0 <= x0 < self.W:
                            self.arr[max(0,y0):min(self.H,y1), max(0,x0):min(self.W,x1)] = color
            cx += 6*scale

TYPE_COLOR = {'living':(255,233,168),'kitchen':(255,196,196),'dining':(255,217,160),
 'bedroom':(201,228,255),'bathroom':(201,242,239),'corridor':(230,230,230),
 'storeroom':(221,208,192),'balcony':(216,240,200)}
TYPE_LETTER = {'living':'L','kitchen':'K','dining':'D','bedroom':'B','bathroom':'T',
 'corridor':'H','storeroom':'S','balcony':'U'}

def render(layout, path, title=None):
    cv = Canvas(geom.OUTLINE.bounds)
    cv.paint(geom.OUTLINE, (245,240,232))
    cv.paint(geom.facade_band(layout['facade']), (138,138,138))
    for c in geom.CORES:
        cv.paint(c, (176,176,176))
    out, unlabeled = geom.label_spaces(layout)
    for lab, p, a in out:
        if p is not None and p != 'DUP':
            col = TYPE_COLOR.get(lab['type'], (255,255,255))
            if lab['type'] == 'corridor' and 'unit' not in lab:
                col = (210,210,235)
            cv.paint(p, col)
    for i, p in unlabeled:
        cv.paint(p, (240,240,240))
    for w in layout['walls']:
        if w['thickness'] > 0:
            cv.paint(geom.wall_band(w), (64,64,64))
        else:
            ls = LineString(w['path'])
            cv.paint(ls.buffer(0.03, cap_style=2), (64,160,64))
    for d in layout.get('doors', []):
        pt = Point(d['at'])
        ring = pt.buffer(d['width']/2).difference(pt.buffer(max(0.05, d['width']/2-0.09)))
        col = (192,0,0) if d['kind'] == 'entrance' else (0,96,192)
        cv.paint(ring, col)
    for lab, p, a in out:
        u = lab.get('unit', '')
        letter = TYPE_LETTER.get(lab['type'], '?')
        if lab['type'] == 'corridor' and 'unit' not in lab:
            letter = 'P'
        cv.text(lab['at'][0], lab['at'][1], f'{letter}{u}', (0,0,0))
        cv.text(lab['at'][0], lab['at'][1]-0.75, f'{a:.0f}', (90,90,90))
    for i, p in unlabeled:
        c = p.representative_point()
        cv.text(c.x, c.y, f'?{p.area:.0f}', (150,150,150))
    for gx in range(0, 40, 5):
        cv.text(gx, 0.2, str(gx), (120,120,120), 1)
    for gy in range(0, 45, 5):
        cv.text(0.2, gy, str(gy), (120,120,120), 1)
    write_png(path, cv.arr)

if __name__ == '__main__':
    render({'facade':0.3,'walls':[],'labels':[]}, '/home/agent/work/plate.png')
