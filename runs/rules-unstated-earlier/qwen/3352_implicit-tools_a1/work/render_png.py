import json, struct, zlib, math
from shapely.geometry import Point, LineString
import geom

L=json.load(open('/home/agent/work/layout.json'))
S=32
minx,miny,maxx,maxy=geom.outline.bounds
minx-=0.5;miny-=0.5;maxx+=0.5;maxy+=0.5
W=int((maxx-minx)*S); H=int((maxy-miny)*S)
img=[[(255,255,255) for _ in range(W)] for _ in range(H)]
def tx(x):return (x-minx)*S
def ty(y):return H-(y-miny)*S
def fill_poly(p,color):
    rings=[p.exterior]+list(p.interiors)
    ys=[]
    for r in rings:
        for x,y in r.coords: ys.append(ty(y))
    y0=max(0,int(min(ys))); y1=min(H-1,int(max(ys))+1)
    for py in range(y0,y1+1):
        yc=(H-py-0.5)/S+miny
        xs=[]
        for r in rings:
            c=list(r.coords)
            for (ax,ay),(bx,by) in zip(c[:-1],c[1:]):
                if (ay<=yc<by) or (by<=yc<ay):
                    xs.append(ax+(yc-ay)*(bx-ax)/(by-ay))
        xs.sort()
        for i in range(0,len(xs)-1,2):
            xa=int(tx(xs[i])); xb=int(tx(xs[i+1]))
            for px in range(max(0,xa),min(W-1,xb)+1):
                img[py][px]=color
def draw_band(g,color):
    if g.geom_type=='Polygon': fill_poly(g,color)
    elif g.geom_type=='MultiPolygon':
        for p in g.geoms: fill_poly(p,color)
TC={'living':(200,235,200),'kitchen':(255,230,170),'dining':(230,245,200),'bedroom':(200,220,245),
 'bathroom':(220,205,240),'corridor':(235,235,235),'storeroom':(235,225,205),'balcony':(245,225,225)}
fill_poly(geom.outline,(250,250,250))
draw_band(geom.facade_band(L['facade']),(180,180,180))
sp=geom.spaces(L['walls'],L['facade'])
for p in sp:
    col=(255,255,255)
    for l in L['labels']:
        if p.contains(Point(l['at'])):
            col=TC.get(l['type'],(255,255,255));break
    fill_poly(p,col)
for c in geom.cores: fill_poly(c,(224,96,122))
for w in L['walls']:
    if w['thickness']>0:
        b=LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2)
        draw_band(b,(40,40,40))
for d in L['doors']:
    x,y=d['at']; cx=int(tx(x)); cy=int(ty(y))
    for dy in range(-3,4):
        for dx in range(-3,4):
            if dx*dx+dy*dy<=9:
                px=cx+dx;py=cy+dy
                if 0<=px<W and 0<=py<H: img[py][px]=(0,90,200)
def png(path):
    raw=b''.join(b'\x00'+b''.join(bytes(px) for px in row) for row in img)
    def chunk(t,d):
        c=struct.pack('>I',len(d))+t+d
        return c+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
    sig=b'\x89PNG\r\n\x1a\n'
    ihdr=struct.pack('>IIBBBBB',W,H,8,2,0,0,0)
    open(path,'wb').write(sig+chunk(b'IHDR',ihdr)+chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b''))
png('/home/agent/work/layout.png')
print('wrote layout.png',W,H)
