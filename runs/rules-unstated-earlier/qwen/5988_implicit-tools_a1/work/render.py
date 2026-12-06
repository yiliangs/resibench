import zlib, struct, math

FONT = {
 'a':["010","101","111","101","101"],'b':["110","101","110","101","110"],
 'c':["011","100","100","100","011"],'d':["110","101","101","101","110"],
 'e':["111","100","110","100","111"],'f':["111","100","110","100","100"],
 'g':["011","100","101","101","011"],'h':["101","101","111","101","101"],
 'i':["111","010","010","010","111"],'j':["001","001","001","101","010"],
 'k':["101","101","110","101","101"],'l':["100","100","100","100","111"],
 'm':["101","111","111","101","101"],'n':["110","101","101","101","101"],
 'o':["010","101","101","101","010"],'p':["110","101","110","100","100"],
 'q':["010","101","101","111","011"],'r':["110","101","110","101","101"],
 's':["011","100","010","001","110"],'t':["111","010","010","010","010"],
 'u':["101","101","101","101","111"],'v':["101","101","101","101","010"],
 'w':["101","101","111","111","101"],'x':["101","101","010","101","101"],
 'y':["101","101","010","010","010"],'z':["111","001","010","100","111"],
 '0':["111","101","101","101","111"],'1':["010","110","010","010","111"],
 '2':["111","001","111","100","111"],'3':["111","001","111","001","111"],
 '4':["101","101","111","001","001"],'5':["111","100","111","001","111"],
 '6':["111","100","111","101","111"],'7':["111","001","001","010","010"],
 '8':["111","101","111","101","111"],'9':["111","101","111","001","111"],
 ' ':["000","000","000","000","000"],'.':["000","000","000","000","010"],
 '-':["000","000","111","000","000"],':':["000","010","000","010","000"],
}

class Canvas:
    def __init__(self, w, h, bg=(255,255,255)):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w*h))
    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y*self.w + x)*3
            self.px[i:i+3] = bytes(c)
    def fill_rings(self, rings, color):
        # rings: list of list of (x,y) in pixel coords; even-odd fill
        edges = []
        ymin = self.h; ymax = 0
        for r in rings:
            for i in range(len(r)-1):
                x1,y1 = r[i]; x2,y2 = r[i+1]
                if y1 == y2: continue
                edges.append((x1,y1,x2,y2))
                ymin = min(ymin, y1, y2); ymax = max(ymax, y1, y2)
        y0 = max(0, int(math.floor(ymin))); y1 = min(self.h-1, int(math.ceil(ymax)))
        for y in range(y0, y1+1):
            yc = y + 0.5
            xs = []
            for x1,y1_,x2,y2 in edges:
                if (y1_ <= yc < y2) or (y2 <= yc < y1_):
                    t = (yc - y1_)/(y2 - y1_)
                    xs.append(x1 + t*(x2-x1))
            xs.sort()
            for k in range(0, len(xs)-1, 2):
                xa = int(math.ceil(xs[k]-0.5)); xb = int(math.floor(xs[k+1]-0.5))
                for x in range(max(0,xa), min(self.w-1,xb)+1):
                    self.set(x, y, color)
    def fill_poly(self, pts, color):
        self.fill_rings([list(pts)+[pts[0]]], color)
    def thick_line(self, pts, width, color):
        for i in range(len(pts)-1):
            x1,y1 = pts[i]; x2,y2 = pts[i+1]
            dx,dy = x2-x1, y2-y1
            L = math.hypot(dx,dy)
            if L == 0: continue
            nx,ny = -dy/L*width/2, dx/L*width/2
            self.fill_poly([(x1+nx,y1+ny),(x2+nx,y2+ny),(x2-nx,y2-ny),(x1-nx,y1-ny)], color)
        for x,y in pts:
            r = width/2
            self.fill_poly([(x-r,y-r),(x+r,y-r),(x+r,y+r),(x-r,y+r)], color)
    def circle(self, cx, cy, r, color, width=2):
        n = 28
        outer = [(cx+r*math.cos(2*math.pi*i/n), cy+r*math.sin(2*math.pi*i/n)) for i in range(n)]
        inner = [(cx+(r-width)*math.cos(2*math.pi*i/n), cy+(r-width)*math.sin(2*math.pi*i/n)) for i in range(n)]
        self.fill_rings([outer+[outer[0]], inner+[inner[0]]], color)
    def text(self, x, y, s, color, scale=2):
        cx = x
        for ch in s.lower():
            g = FONT.get(ch, FONT[' '])
            for ry, row in enumerate(g):
                for rx, b in enumerate(row):
                    if b == '1':
                        for sy in range(scale):
                            for sx in range(scale):
                                self.set(int(cx+rx*scale+sx), int(y+ry*scale+sy), color)
            cx += 4*scale
    def png(self, path):
        raw = b''.join(b'\x00' + bytes(self.px[y*self.w*3:(y+1)*self.w*3]) for y in range(self.h))
        def chunk(tag, data):
            c = struct.pack('>I', len(data)) + tag + data
            return c + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)
        sig = b'\x89PNG\r\n\x1a\n'
        ihdr = struct.pack('>IIBBBBB', self.w, self.h, 8, 2, 0, 0, 0)
        open(path,'wb').write(sig + chunk(b'IHDR', ihdr) + chunk(b'IDAT', zlib.compress(raw, 6)) + chunk(b'IEND', b''))
