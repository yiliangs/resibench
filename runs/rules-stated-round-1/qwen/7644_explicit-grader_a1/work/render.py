import zlib, struct, math

def write_png(path, w, h, pix):
    # pix: bytearray of RGB rows, length w*h*3
    raw = b''.join(b'\x00' + bytes(pix[y*w*3:(y+1)*w*3]) for y in range(h))
    def chunk(typ, data):
        c = struct.pack('>I', len(data)) + typ + data
        return c + struct.pack('>I', zlib.crc32(typ + data) & 0xffffffff)
    png = b'\x89PNG\r\n\x1a\n'
    png += chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0))
    png += chunk(b'IDAT', zlib.compress(raw, 6))
    png += chunk(b'IEND', b'')
    open(path, 'wb').write(png)

class Canvas:
    def __init__(self, w, h, bg=(255,255,255)):
        self.w, self.h = w, h
        self.pix = bytearray(bytes(bg) * (w*h))
    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y*self.w + x)*3
            self.pix[i:i+3] = bytes(c)
    def fill_poly(self, pts, c):
        # pts in pixel coords, scanline fill
        if not pts: return
        ys = [p[1] for p in pts]
        y0, y1 = max(0, int(math.floor(min(ys)))), min(self.h-1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y0, y1+1):
            yc = y + 0.5
            xs = []
            for i in range(n):
                x1, yy1 = pts[i]; x2, yy2 = pts[(i+1) % n]
                if (yy1 <= yc < yy2) or (yy2 <= yc < yy1):
                    xs.append(x1 + (yc-yy1)*(x2-x1)/(yy2-yy1))
            xs.sort()
            for k in range(0, len(xs)-1, 2):
                xa, xb = int(math.ceil(xs[k])), int(math.floor(xs[k+1]))
                for x in range(max(0,xa), min(self.w-1, xb)+1):
                    self.set(x, y, c)
    def line(self, p1, p2, c, t=1):
        x1,y1 = p1; x2,y2 = p2
        L = math.hypot(x2-x1, y2-y1)
        steps = max(1, int(L*2))
        r = t/2
        for i in range(steps+1):
            x = x1 + (x2-x1)*i/steps; y = y1 + (y2-y1)*i/steps
            for dx in range(int(-r), int(r)+1):
                for dy in range(int(-r), int(r)+1):
                    if dx*dx+dy*dy <= r*r+0.5:
                        self.set(int(x)+dx, int(y)+dy, c)
    def text(self, x, y, s, c=(0,0,0), scale=1):
        # tiny 3x5 font
        F = {
        '0':['111','101','101','101','111'],'1':['010','110','010','010','111'],
        '2':['111','001','111','100','111'],'3':['111','001','111','001','111'],
        '4':['101','101','111','001','001'],'5':['111','100','111','001','111'],
        '6':['111','100','111','101','111'],'7':['111','001','010','010','010'],
        '8':['111','101','111','101','111'],'9':['111','101','111','001','111'],
        'A':['010','101','111','101','101'],'B':['110','101','110','101','110'],
        'C':['011','100','100','100','011'],'D':['110','101','101','101','110'],
        'E':['111','100','110','100','111'],'F':['111','100','110','100','100'],
        'G':['011','100','101','101','011'],'H':['101','101','111','101','101'],
        'I':['111','010','010','010','111'],'J':['001','001','001','101','010'],
        'K':['101','101','110','101','101'],'L':['100','100','100','100','111'],
        'M':['101','111','111','101','101'],'N':['101','111','111','111','101'],
        'O':['010','101','101','101','010'],'P':['110','101','110','100','100'],
        'Q':['010','101','101','011','001'],'R':['110','101','110','101','101'],
        'S':['011','100','010','001','110'],'T':['111','010','010','010','010'],
        'U':['101','101','101','101','111'],'V':['101','101','101','101','010'],
        'W':['101','101','111','111','101'],'X':['101','101','010','101','101'],
        'Y':['101','101','010','010','010'],'Z':['111','001','010','100','111'],
        '.':['000','000','000','000','010'],'-':['000','000','111','000','000'],
        ':':['000','010','000','010','000'],' ':['000','000','000','000','000'],
        '/':['001','001','010','100','100'],'(':['001','010','010','010','001'],
        ')':['100','010','010','010','100'],'+':['000','010','111','010','000'],
        }
        cx = x
        for ch in s.upper():
            g = F.get(ch, F[' '])
            for ry, row in enumerate(g):
                for rx, v in enumerate(row):
                    if v == '1':
                        for sx in range(scale):
                            for sy in range(scale):
                                self.set(cx+rx*scale+sx, y+ry*scale+sy, c)
            cx += 4*scale
    def save(self, path):
        write_png(path, self.w, self.h, self.pix)
