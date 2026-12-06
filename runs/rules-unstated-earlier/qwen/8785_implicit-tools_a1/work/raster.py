import zlib, struct
import check as C, design as D
from frame import OUT_L, CORES_L

walls, faces, solid, labels, net, used = C.analyse(verbose=False)
S = 24
minx, miny, maxx, maxy = OUT_L.bounds
W, H = int((maxx-minx+2)*S), int((maxy-miny+2)*S)
def X(x): return (x-minx+1)*S
def Y(y): return H-(y-miny+1)*S

buf = bytearray([255]) * (W*H*3)
def put(x, y, rgb):
    if 0 <= x < W and 0 <= y < H:
        i = (y*W+x)*3
        buf[i:i+3] = bytes(rgb)

def fill(pts, rgb):
    ys = [p[1] for p in pts]
    y0, y1 = max(0, int(min(ys))), min(H-1, int(max(ys))+1)
    n = len(pts)
    for y in range(y0, y1+1):
        yc = y+0.5
        xs = []
        for i in range(n):
            ax, ay = pts[i]; bx, by = pts[(i+1) % n]
            if (ay <= yc < by) or (by <= yc < ay):
                xs.append(ax + (yc-ay)*(bx-ax)/(by-ay))
        xs.sort()
        for a, b in zip(xs[::2], xs[1::2]):
            for x in range(max(0, int(a)), min(W-1, int(b)+1)):
                put(x, y, rgb)

def outline(pts, rgb):
    n = len(pts)
    for i in range(n):
        ax, ay = pts[i]; bx, by = pts[(i+1) % n]
        steps = int(max(abs(bx-ax), abs(by-ay)))+1
        for k in range(steps+1):
            t = k/steps
            put(int(ax+(bx-ax)*t), int(ay+(by-ay)*t), rgb)

COL = {'living':(255,214,150),'kitchen':(255,235,170),'dining':(255,224,190),
       'bedroom':(200,225,255),'bathroom':(195,238,228),'corridor':(232,232,232),
       'storeroom':(222,212,198),'balcony':(212,240,190)}
fill([(X(x), Y(y)) for x, y in OUT_L.exterior.coords], (247,247,247))
for l in labels:
    fill([(X(x), Y(y)) for x, y in l['face'].exterior.coords], COL[l['typ']])
for t, p in CORES_L:
    fill([(X(x), Y(y)) for x, y in p.exterior.coords], (90,90,90))
for o, c, u, v, t in walls:
    if t == 0: continue
    b = C.band(o, c, u, v, t)
    fill([(X(x), Y(y)) for x, y in b.exterior.coords], (30,30,30))
outline([(X(x), Y(y)) for x, y in OUT_L.exterior.coords], (0,0,0))
for o, c, s, w, kind in D.DOORS:
    if o == 'h': x0, y0, x1, y1 = s-w/2, c, s+w/2, c
    else: x0, y0, x1, y1 = c, s-w/2, c, s+w/2
    col = (220,40,40) if kind == 'entrance' else (250,160,30)
    steps = int(max(abs(X(x1)-X(x0)), abs(Y(y1)-Y(y0))))+1
    for k in range(steps+1):
        t = k/steps
        px, py = X(x0)+(X(x1)-X(x0))*t, Y(y0)+(Y(y1)-Y(y0))*t
        for dx in (-1,0,1):
            for dy in (-1,0,1):
                put(int(px)+dx, int(py)+dy, col)

raw = b''.join(b'\x00'+bytes(buf[y*W*3:(y+1)*W*3]) for y in range(H))
def chunk(tag, data):
    return struct.pack('>I', len(data))+tag+data+struct.pack('>I', zlib.crc32(tag+data) & 0xffffffff)
png = b'\x89PNG\r\n\x1a\n'
png += chunk(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0))
png += chunk(b'IDAT', zlib.compress(raw, 6))
png += chunk(b'IEND', b'')
open('/home/agent/work/plan.png', 'wb').write(png)
print('png', W, H)
