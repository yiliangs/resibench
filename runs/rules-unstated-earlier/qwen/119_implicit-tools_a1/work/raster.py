import numpy as np, zlib, struct, math
from shapely.geometry import LineString, Polygon
import floorlib as F

FONT = {
 'A':["01110","10001","10001","11111","10001","10001","10001"],
 'B':["11110","10001","10001","11110","10001","10001","11110"],
 'C':["01111","10000","10000","10000","10000","10000","01111"],
 'D':["11110","10001","10001","10001","10001","10001","11110"],
 'E':["11111","10000","10000","11110","10000","10000","11111"],
 'F':["11111","10000","10000","11110","10000","10000","10000"],
 'G':["01111","10000","10000","10111","10001","10001","01111"],
 'H':["10001","10001","10001","11111","10001","10001","10001"],
 'I':["11111","00100","00100","00100","00100","00100","11111"],
 'J':["00111","00010","00010","00010","00010","10010","01100"],
 'K':["10001","10010","10100","11000","10100","10010","10001"],
 'L':["10000","10000","10000","10000","10000","10000","11111"],
 'M':["10001","11011","10101","10101","10001","10001","10001"],
 'N':["10001","11001","10101","10011","10001","10001","10001"],
 'O':["01110","10001","10001","10001","10001","10001","01110"],
 'P':["11110","10001","10001","11110","10000","10000","10000"],
 'Q':["01110","10001","10001","10001","10101","10010","01101"],
 'R':["11110","10001","10001","11110","10100","10010","10001"],
 'S':["01111","10000","10000","01110","00001","00001","11110"],
 'T':["11111","00100","00100","00100","00100","00100","00100"],
 'U':["10001","10001","10001","10001","10001","10001","01110"],
 'V':["10001","10001","10001","10001","10001","01010","00100"],
 'W':["10001","10001","10001","10101","10101","11011","10001"],
 'X':["10001","10001","01010","00100","01010","10001","10001"],
 'Y':["10001","10001","01010","00100","00100","00100","00100"],
 'Z':["11111","00001","00010","00100","01000","10000","11111"],
 '0':["01110","10001","10011","10101","11001","10001","01110"],
 '1':["00100","01100","00100","00100","00100","00100","01110"],
 '2':["01110","10001","00001","00110","01000","10000","11111"],
 '3':["11110","00001","00001","01110","00001","00001","11110"],
 '4':["00010","00110","01010","10010","11111","00010","00010"],
 '5':["11111","10000","10000","11110","00001","00001","11110"],
 '6':["01110","10000","10000","11110","10001","10001","01110"],
 '7':["11111","00001","00010","00100","01000","01000","01000"],
 '8':["01110","10001","10001","01110","10001","10001","01110"],
 '9':["01110","10001","10001","01111","00001","00001","01110"],
 '.':["00000","00000","00000","00000","00000","00000","00100"],
 '-':["00000","00000","00000","11111","00000","00000","00000"],
 ' ':["00000","00000","00000","00000","00000","00000","00000"],
 ':':["00000","00100","00000","00000","00100","00000","00000"],
}

class Canvas:
    def __init__(self, w, h, bg=(255,255,255)):
        self.w, self.h = w, h
        self.a = np.zeros((h, w, 3), np.uint8)
        self.a[:] = bg
    def fill_poly(self, pts, color):
        # pts in pixel coords, even-odd scanline
        if len(pts) < 3: return
        ys = [p[1] for p in pts]
        y0, y1 = max(0, int(math.floor(min(ys)))), min(self.h-1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y0, y1+1):
            yc = y + 0.5
            xs = []
            for i in range(n):
                x1, yy1 = pts[i]; x2, yy2 = pts[(i+1) % n]
                if (yy1 <= yc < yy2) or (yy2 <= yc < yy1):
                    xs.append(x1 + (yc - yy1) * (x2 - x1) / (yy2 - yy1))
            xs.sort()
            for k in range(0, len(xs)-1, 2):
                xa, xb = int(math.ceil(xs[k])), int(math.floor(xs[k+1]))
                if xb >= xa and xa < self.w:
                    self.a[y, max(0,xa):min(self.w,xb+1)] = color
    def line(self, p1, p2, color, w=1):
        x1, y1 = p1; x2, y2 = p2
        L = max(abs(x2-x1), abs(y2-y1), 1)
        for i in range(int(L)+1):
            t = i / L
            x, y = x1 + (x2-x1)*t, y1 + (y2-y1)*t
            r = w // 2
            xi, yi = int(round(x)), int(round(y))
            self.a[max(0,yi-r):yi+r+1, max(0,xi-r):xi+r+1] = color
    def text(self, x, y, s, color=(0,0,0), sc=1):
        cx = x
        for ch in s.upper():
            g = FONT.get(ch, FONT[' '])
            for ry, row in enumerate(g):
                for rx, v in enumerate(row):
                    if v == '1':
                        self.a[y+ry*sc:y+ry*sc+sc, cx+rx*sc:cx+rx*sc+sc] = color
            cx += 6 * sc
    def save(self, path):
        raw = b''.join(b'\x00' + self.a[y].tobytes() for y in range(self.h))
        def chunk(tag, data):
            c = struct.pack('>I', len(data)) + tag + data
            return c + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)
        png = b'\x89PNG\r\n\x1a\n'
        png += chunk(b'IHDR', struct.pack('>IIBBBBB', self.w, self.h, 8, 2, 0, 0, 0))
        png += chunk(b'IDAT', zlib.compress(raw, 6))
        png += chunk(b'IEND', b'')
        open(path, 'wb').write(png)

TYPE_LETTER = {'living':'L','kitchen':'K','bedroom':'B','bathroom':'T','corridor':'C','storeroom':'S','dining':'D','balcony':'Y'}
UCOL = {0:(244,169,168),1:(168,200,244),2:(184,224,168),3:(244,217,168),4:(211,184,244),5:(168,232,224),None:(232,232,232)}

def render_png(layout, path='/home/agent/work/plan.png', scale=16, areas=True):
    inner, spaces = F.build(layout, with_doors=False)
    ls = F.label_spaces(layout, spaces)
    W, H = int(56*scale), int(31*scale)
    cv = Canvas(W, H)
    def T(x, y): return (x*scale, H - y*scale)
    def P(coords): return [T(x, y) for x, y in coords]
    cv.fill_poly(P(F.OUTLINE.exterior.coords), (201,201,201))
    cv.fill_poly(P(inner.exterior.coords), (255,255,255))
    for lab, s in ls:
        if s is None: continue
        cv.fill_poly(P(s.exterior.coords), UCOL.get(lab.get('unit'), (238,238,238)))
    used = {id(s) for _, s in ls if s is not None}
    for s in spaces:
        if id(s) not in used:
            cv.fill_poly(P(s.exterior.coords), (255,255,255))
    for ct, cg in F.CORES:
        cv.fill_poly(P(cg.exterior.coords), (110,110,110))
    for w in layout['walls']:
        if w['thickness'] > 0:
            b = F.wall_band(w)
            for g in (b.geoms if hasattr(b, 'geoms') else [b]):
                cv.fill_poly(P(g.exterior.coords), (30,30,30))
        else:
            p = LineString(w['path']).coords
            for i in range(len(p)-1):
                cv.line(T(*p[i]), T(*p[i+1]), (30,30,30), 1)
    for d in layout['doors']:
        seg = F.door_segment(layout, d)
        if seg is not None:
            cv.fill_poly(P(seg.exterior.coords), (46,204,64))
    # grid
    for gx in range(0, 56, 5):
        cv.line(T(gx,0), T(gx,31), (225,225,225), 1)
        cv.text(int(gx*scale)+2, H-9, str(gx), (150,150,150))
    for gy in range(0, 31, 5):
        cv.line(T(0,gy), T(56,gy), (225,225,225), 1)
        cv.text(2, int(H-gy*scale)-9, str(gy), (150,150,150))
    for ct, cg in F.CORES:
        c = cg.representative_point(); x, y = T(c.x, c.y)
        cv.text(int(x)-12, int(y)-3, ct[:5], (255,255,255))
    for lab, s in ls:
        if s is None:
            x, y = T(*lab['at']); cv.text(int(x)-10, int(y), 'MISS', (255,0,0)); continue
        c = s.representative_point(); x, y = T(c.x, c.y)
        u = lab.get('unit')
        t = TYPE_LETTER.get(lab['type'], '?')
        s1 = f'{t}{u}' if u is not None else f'{t}PUB'
        cv.text(int(x)-len(s1)*3, int(y)-8, s1, (20,20,20))
        if areas:
            s2 = f'{s.area:.1f}'
            cv.text(int(x)-len(s2)*3, int(y)+2, s2, (70,70,70))
    cv.save(path)

if __name__ == '__main__':
    import json, sys
    layout = json.load(open(sys.argv[1] if len(sys.argv) > 1 else '/home/agent/work/layout.json'))
    render_png(layout)
