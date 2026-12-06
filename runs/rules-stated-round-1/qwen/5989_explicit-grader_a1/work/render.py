import json, math, zlib, struct
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from shapely import affinity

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
 'C':["01110","10001","10000","10000","10000","10001","01110"],
 'S':["01111","10000","10000","01110","00001","00001","11110"],
 'D':["11110","10001","10001","10001","10001","10001","11110"],
 'W':["10001","10001","10001","10101","10101","11011","10001"],
 'X':["10001","10001","01010","00100","01010","10001","10001"],
 '.':["00000","00000","00000","00000","00000","00000","00100"],
 '-':["00000","00000","00000","11111","00000","00000","00000"],
 ' ':["00000","00000","00000","00000","00000","00000","00000"],
}

class Canvas:
    def __init__(self, bounds, scale=22, pad=20, bg=(255,255,255)):
        x0,y0,x1,y1 = bounds
        self.x0, self.y0 = x0-pad/scale, y0-pad/scale
        self.W = int((x1-x0)*scale)+2*pad
        self.H = int((y1-y0)*scale)+2*pad
        self.scale = scale
        self.img = np.zeros((self.H,self.W,3), dtype=np.uint8)
        self.img[:,:] = bg
    def px(self, p):
        return ((p[0]-self.x0)*self.scale, self.H-1-(p[1]-self.y0)*self.scale)
    def fill(self, geom, color):
        if geom.is_empty: return
        polys = []
        if geom.geom_type == 'Polygon': polys=[geom]
        elif geom.geom_type in ('MultiPolygon','GeometryCollection'):
            for g in geom.geoms:
                if g.geom_type=='Polygon': polys.append(g)
                elif g.geom_type=='MultiPolygon': polys.extend(list(g.geoms))
        for poly in polys:
            rings = [np.array(poly.exterior.coords)] + [np.array(r.coords) for r in poly.interiors]
            pix = [np.array([self.px(p) for p in r]) for r in rings]
            ys = np.concatenate([p[:,1] for p in pix])
            ymin = max(0,int(np.floor(ys.min()))); ymax=min(self.H-1,int(np.ceil(ys.max())))
            for y in range(ymin, ymax+1):
                yc = y+0.5
                xs = []
                for p in pix:
                    n=len(p)
                    for i in range(n-1):
                        ax,ay = p[i]; bx,by = p[i+1]
                        if (ay<=yc<by) or (by<=yc<ay):
                            xs.append(ax + (yc-ay)*(bx-ax)/(by-ay))
                xs.sort()
                for i in range(0,len(xs)-1,2):
                    a=int(math.ceil(xs[i]-0.5)); b=int(math.floor(xs[i+1]-0.5))
                    if b>=a:
                        a=max(a,0); b=min(b,self.W-1)
                        self.img[y,a:b+1] = color
    def line(self, coords, color, w=1):
        g = LineString(coords).buffer(w/2, cap_style=2, join_style=2)
        self.fill(g, color)
    def text(self, s, at, color=(0,0,0), size=1):
        x,y = self.px(at)
        x = int(x - len(s)*3*size); y=int(y-3*size)
        for ch in s:
            g = FONT.get(ch.upper(), FONT[' '])
            for r in range(7):
                for c in range(5):
                    if g[r][c]=='1':
                        yy=y+r*size; xx=x+c*size
                        if 0<=yy<self.H and 0<=xx<self.W:
                            self.img[yy:yy+size, xx:xx+size] = color
            x += 6*size
    def save(self, path):
        raw = b''.join(b'\x00'+self.img[y].tobytes() for y in range(self.H))
        def chunk(t,d):
            return struct.pack('>I',len(d))+t+d+struct.pack('>I', zlib.crc32(t+d)&0xffffffff)
        png = b'\x89PNG\r\n\x1a\n'
        png += chunk(b'IHDR', struct.pack('>IIBBBBB', self.W,self.H,8,2,0,0,0))
        png += chunk(b'IDAT', zlib.compress(raw,6))
        png += chunk(b'IEND', b'')
        open(path,'wb').write(png)

def load():
    INP = json.load(open('/home/agent/work/input.json'))
    def poly(p):
        if isinstance(p, dict): return Polygon(p['exterior'], p.get('holes',[]))
        return Polygon(p)
    return INP, Polygon(INP['outline']), [(c['type'], poly(c['polygon'])) for c in INP['cores']]

if __name__ == '__main__':
    INP, outline, cores = load()
    c = Canvas(outline.bounds, scale=20)
    c.fill(outline, (235,235,235))
    c.line(list(outline.exterior.coords), (0,0,0), 0.3)
    for t,p in cores:
        c.fill(p, (120,120,120) if t=='staircase' else (170,140,110))
    for i,p in enumerate(INP['outline']):
        c.text(str(i), (p[0],p[1]), (200,0,0), 1)
    c.save('/home/agent/work/plate.png')
    print('ok')
