import zlib, struct, json, sys
from shapely.geometry import Polygon, MultiPolygon, LineString, Point
def write_png(fn, W, H, px):
    raw=b''.join(b'\x00'+bytes(px[y*W*3:(y+1)*W*3]) for y in range(H))
    def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
    open(fn,'wb').write(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',W,H,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw,6))+chunk(b'IEND',b''))
class Canvas:
    def __init__(s,xmax,ymax,ppm=20,margin=1):
        s.ppm=ppm;s.m=margin;s.W=int((xmax+2*margin)*ppm);s.H=int((ymax+2*margin)*ppm)
        s.px=bytearray([255]*(s.W*s.H*3));s.ymax=ymax
    def tp(s,x,y): return ((x+s.m)*s.ppm, (s.ymax+s.m-y)*s.ppm)
    def fillring(s,rings,col):
        # scanline even-odd over list of rings
        edges=[]
        for r in rings:
            pts=[s.tp(*p) for p in r]
            for i in range(len(pts)):
                a=pts[i];b=pts[(i+1)%len(pts)]
                if a[1]!=b[1]: edges.append((a,b))
        for yy in range(s.H):
            yc=yy+0.5;xs=[]
            for a,b in edges:
                if (a[1]<=yc)!=(b[1]<=yc):
                    xs.append(a[0]+(yc-a[1])*(b[0]-a[0])/(b[1]-a[1]))
            xs.sort()
            for i in range(0,len(xs)-1,2):
                for xx in range(max(0,int(xs[i]+0.5)),min(s.W,int(xs[i+1]+0.5))):
                    k=(yy*s.W+xx)*3;s.px[k:k+3]=bytes(col)
    def fill(s,g,col):
        if g.is_empty: return
        gs=g.geoms if hasattr(g,'geoms') else [g]
        for p in gs:
            if p.geom_type!='Polygon': continue
            s.fillring([list(p.exterior.coords)[:-1]]+[list(h.coords)[:-1] for h in p.interiors],col)
    def dot(s,x,y,col,r=2):
        cx,cy=s.tp(x,y)
        for dy in range(-r,r+1):
            for dx in range(-r,r+1):
                X=int(cx+dx);Y=int(cy+dy)
                if 0<=X<s.W and 0<=Y<s.H:
                    k=(Y*s.W+X)*3;s.px[k:k+3]=bytes(col)
    def grid(s,step=1,col=(225,225,225)):
        for i in range(0,int(s.W/s.ppm)):
            X=int((i)*s.ppm)
            for Y in range(s.H):
                k=(Y*s.W+X)*3;s.px[k:k+3]=bytes(col if (i-s.m)%5 else (180,180,180))
        for j in range(0,int(s.H/s.ppm)):
            Y=int(j*s.ppm)
            for X in range(s.W):
                k=(Y*s.W+X)*3;s.px[k:k+3]=bytes(col if (j-s.m)%5 else (180,180,180))
    def save(s,fn): write_png(fn,s.W,s.H,s.px)
