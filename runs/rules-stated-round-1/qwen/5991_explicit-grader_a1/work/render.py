import json, sys, zlib, struct, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

data = json.load(open('input.json'))
outline = Polygon(data['outline'])
S = 20
W = int(43*S); H = int(40*S)
buf = bytearray([255])*(W*H*3)

def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y*W+x)*3
        buf[i], buf[i+1], buf[i+2] = c

def tx(p): return (p[0]*S, H-1-p[1]*S)

def fill(poly, c):
    if poly.is_empty: return
    polys = list(poly.geoms) if poly.geom_type == 'MultiPolygon' else [poly]
    for p in polys:
        rings = [list(p.exterior.coords)] + [list(r.coords) for r in p.interiors]
        edges = []
        for r in rings:
            pts = [tx(q) for q in r]
            for i in range(len(pts)-1):
                x0,y0 = pts[i]; x1,y1 = pts[i+1]
                if y0 != y1: edges.append((x0,y0,x1,y1))
        ys = [e[1] for e in edges]+[e[3] for e in edges]
        for yy in range(max(0,int(min(ys))), min(H, int(max(ys))+1)):
            yc = yy+0.5
            xs = []
            for x0,y0,x1,y1 in edges:
                if (y0 <= yc < y1) or (y1 <= yc < y0):
                    xs.append(x0 + (yc-y0)*(x1-x0)/(y1-y0))
            xs.sort()
            for k in range(0, len(xs)-1, 2):
                for xx in range(max(0,int(xs[k])), min(W, int(xs[k+1])+1)):
                    px(xx, yy, c)

def line(a, b, c, w=1):
    x0,y0 = tx(a); x1,y1 = tx(b)
    n = int(max(abs(x1-x0), abs(y1-y0)))+1
    for i in range(n+1):
        t = i/n
        x = x0+(x1-x0)*t; y = y0+(y1-y0)*t
        for dx in range(-(w//2), w//2+1):
            for dy in range(-(w//2), w//2+1):
                px(int(x)+dx, int(y)+dy, c)

FONT = {
'A':'010101111101101','B':'110101110101110','C':'011100100100011','D':'110101101101110',
'E':'111100110100111','F':'111100110100100','G':'011100101101011','H':'101101111101101',
'I':'111010010010111','J':'001001001101010','K':'101101110101101','L':'100100100100111',
'M':'101111111101101','N':'110101101101101','O':'010101101101010','P':'110101110100100',
'Q':'010101101110011','R':'110101110101101','S':'011100010001110','T':'111010010010010',
'U':'101101101101111','V':'101101101101010','W':'101101111111101','X':'101101010101101',
'Y':'101101010010010','Z':'111001010100111','0':'111101101101111','1':'010110010010111',
'2':'111001111100111','3':'111001111001111','4':'101101111001001','5':'111100111001111',
'6':'111100111101111','7':'111001001010010','8':'111101111101111','9':'111101111001111',
'.':'000000000000010','-':'000000111000000',' ':'000000000000000',':':'000010000010000',
'/':'001001010100100','(':'001010010010001',')':'100010010010100'}

def text(s, x, y, c, sc=2):
    s = s.upper()
    cx = x
    for ch in s:
        g = FONT.get(ch, FONT[' '])
        for r in range(5):
            for col in range(3):
                if g[r*3+col] == '1':
                    for dx in range(sc):
                        for dy in range(sc):
                            px(cx+col*sc+dx, y+r*sc+dy, c)
        cx += 4*sc

def disk(p, r, c):
    x,y = tx(p)
    for dx in range(-r, r+1):
        for dy in range(-r, r+1):
            if dx*dx+dy*dy <= r*r: px(int(x)+dx, int(y)+dy, c)

# grid
for g in range(0, 44, 2):
    line((g,0),(g,39.5),(235,235,235))
    text(str(g), g*S+2, H-12, (150,150,150), 1)
for g in range(0, 40, 2):
    line((0,g),(42.5,g),(235,235,235))
    text(str(g), 2, H-g*S-8, (150,150,150), 1)

fill(outline, (245,245,220))
for cc in data['cores']:
    p = Polygon(cc['polygon'])
    col = {'staircase':(210,120,120),'elevator':(120,150,210),'shaft':(160,160,160)}[cc['type']]
    fill(p, col)

if len(sys.argv) > 1:
    lay = json.load(open(sys.argv[1]))
    inner = outline.buffer(-lay['facade'], join_style=2)
    fill(inner, (250,250,240))
    for cc in data['cores']:
        p = Polygon(cc['polygon'])
        col = {'staircase':(210,120,120),'elevator':(120,150,210),'shaft':(160,160,160)}[cc['type']]
        fill(p, col)
    for w in lay['walls']:
        ls = LineString(w['path']); t = w['thickness']
        if t > 0:
            fill(ls.buffer(t/2, cap_style=2, join_style=2), (60,60,60))
        else:
            pts = w['path']
            for i in range(len(pts)-1): line(pts[i], pts[i+1], (0,160,0), 1)
    for d in lay.get('doors', []):
        disk(d['at'], 4, (255,0,0) if d['kind']=='entrance' else (0,0,255))
    colors = [(230,184,255),(184,230,255),(255,230,184),(184,255,204)]
    for lb in lay['labels']:
        u = lb.get('unit')
        col = colors[u] if u is not None else (200,200,200)
        disk(lb['at'], 3, col)
        x,y = tx(lb['at'])
        text(lb['type'][:4]+(str(u) if u is not None else ''), int(x)+5, int(y)-5, (0,0,0), 1)

def chunk(tag, data):
    return struct.pack('>I', len(data)) + tag + data + struct.pack('>I', zlib.crc32(tag+data) & 0xffffffff)
raw = b''.join(b'\x00'+bytes(buf[y*W*3:(y+1)*W*3]) for y in range(H))
png = b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(raw, 6)) + chunk(b'IEND', b'')
open('plot.png','wb').write(png)
print('wrote plot.png', W, H)
