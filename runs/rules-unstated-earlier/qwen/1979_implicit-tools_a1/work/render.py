import zlib, struct
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from shapely import contains_xy
import build as B
from geom import OUT_AB, CORES_AB

SC = 46
PAD = 0.6
minx, miny, maxx, maxy = OUT_AB.bounds
Wpx = int((maxx-minx+2*PAD)*SC); Hpx = int((maxy-miny+2*PAD)*SC)
xs = minx-PAD + (np.arange(Wpx)+0.5)/SC
ys = maxy+PAD - (np.arange(Hpx)+0.5)/SC
X, Y = np.meshgrid(xs, ys)

img = np.full((Hpx, Wpx, 3), 255, np.uint8)

def paint(mask, col): img[mask] = col

facband = OUT_AB.difference(B.INNER)
paint(contains_xy(OUT_AB, X, Y), (225,225,225))
paint(contains_xy(facband, X, Y), (120,120,120))

polys = B.spaces()
name = {}
for at, typ, unit in B.LABELS:
    for i,p in enumerate(polys):
        if p.contains(Point(at)): name[i] = (typ, unit)
COL = {('living',0):(255,235,160),('kitchen',0):(255,205,120),('bedroom',0):(190,220,255),
       ('bathroom',0):(170,235,225),('storeroom',0):(215,205,190),('corridor',0):(235,235,200),
       ('living',1):(255,215,190),('kitchen',1):(255,180,140),('bedroom',1):(200,205,255),
       ('bathroom',1):(160,225,235),('storeroom',1):(205,195,205),('corridor',1):(230,230,205),
       ('corridor',None):(200,200,200)}
for i,p in enumerate(polys):
    t,u = name.get(i,('UNUSED',None))
    paint(contains_xy(p, X, Y), COL.get((t,u),(255,0,255)))
for c in CORES_AB:
    paint(contains_xy(c, X, Y), (70,70,70))
solid = unary_union([B.wall_poly(w) for w in B.W])
paint(contains_xy(solid, X, Y), (30,30,30))
for w in B.W:
    if w['t']==0:
        ln = LineString(w['ab']).buffer(0.02)
        paint(contains_xy(ln, X, Y), (150,150,150))
# doors
for at,wd,kind in B.DOORS:
    pt = Point(at)
    best=None
    for wl in B.W:
        if wl['t']==0: continue
        ln = LineString(wl['ring'] if 'ring' in wl else wl['ab'])
        d = ln.distance(pt)
        if d <= wl['t']/2+1e-6 and (best is None or d<best[0]):
            s=ln.project(pt); a=ln.interpolate(max(0,s-0.05)); b=ln.interpolate(min(ln.length,s+0.05))
            v=np.array([b.x-a.x,b.y-a.y]); v/=np.linalg.norm(v)
            best=(d,wl['t'],v)
    if best is None: continue
    _,t,v = best
    p0=np.array(at)-v*wd/2; p1=np.array(at)+v*wd/2
    n=np.array([-v[1],v[0]])*(t/2+0.03)
    q=Polygon([p0+n,p1+n,p1-n,p0-n])
    paint(contains_xy(q,X,Y),(255,0,0) if kind=='entrance' else (0,160,0))

def png(path, a):
    raw=b''.join(b'\x00'+a[y].tobytes() for y in range(a.shape[0]))
    def chunk(t,d):
        c=struct.pack('>I',len(d))+t+d
        return c+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
    hdr=struct.pack('>IIBBBBB',a.shape[1],a.shape[0],8,2,0,0,0)
    open(path,'wb').write(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',hdr)+chunk(b'IDAT',zlib.compress(raw,6))+chunk(b'IEND',b''))
png('/home/agent/work/plan.png', img)
print('wrote plan.png', img.shape)
