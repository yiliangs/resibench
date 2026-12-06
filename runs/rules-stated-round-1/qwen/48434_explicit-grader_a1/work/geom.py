import json, math, zlib, struct
import numpy as np
from shapely.geometry import Polygon, MultiPolygon, Point, LineString, box
from shapely.ops import polygonize, unary_union
from shapely import affinity

THETA = 46.64765579058513
C, S = math.cos(math.radians(THETA)), math.sin(math.radians(THETA))
def rot(p):
    x,y = p; return (x*C+y*S, -x*S+y*C)
def irot(p):
    u,v = p; return (u*C-v*S, u*S+v*C)

DATA = json.loads(open('/home/agent/work/input.json').read())
OUT = Polygon([rot(p) for p in DATA['outline']])
CORES = []
for c in DATA['cores']:
    poly = c['polygon']
    if isinstance(poly, dict):
        p = Polygon([rot(q) for q in poly['exterior']], [[rot(q) for q in h] for h in poly.get('holes',[])])
    else:
        p = Polygon([rot(q) for q in poly])
    CORES.append((c['type'], p))
CORE_UNION = unary_union([p for _,p in CORES])

def core_verts():
    for t,p in CORES:
        print(t, [(round(u,3),round(v,3)) for u,v in p.exterior.coords])

def build(walls, facade):
    """walls: list of (path, thickness) in rotated coords. Returns (cells, band, wallunion)."""
    inner = OUT.buffer(-facade, join_style=2)
    band = OUT.difference(inner)
    wpolys = []
    for path, th in walls:
        if th <= 0: continue
        ls = LineString(path)
        wpolys.append(ls.buffer(th/2, cap_style=2, join_style=2))
    wu = unary_union(wpolys) if wpolys else Polygon()
    free = inner.difference(wu).difference(CORE_UNION)
    cells = [g for g in (free.geoms if isinstance(free, MultiPolygon) else [free]) if g.area > 0.01]
    return cells, band, wu

def label_cells(cells, labels):
    res = []
    for cell in cells:
        hit = None
        for lb in labels:
            if cell.contains(Point(lb['at'])):
                hit = lb; break
        res.append((cell, hit))
    return res

# ---------- PNG renderer ----------
def write_png(path, w, h, pix):
    raw = b''.join(b'\x00'+bytes(v for p in pix[y*w:(y+1)*w] for v in p) for y in range(h))
    def chunk(typ, data):
        c = struct.pack('>I', len(data))+typ+data
        return c+struct.pack('>I', zlib.crc32(typ+data)&0xffffffff)
    png = b'\x89PNG\r\n\x1a\n'
    png += chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0))
    png += chunk(b'IDAT', zlib.compress(raw, 6))
    png += chunk(b'IEND', b'')
    open(path,'wb').write(png)

def render(path, walls, facade, labels, doors, scale=20, show_cells=None):
    minx,miny,maxx,maxy = OUT.bounds
    pad = 1.0
    W = int((maxx-minx+2*pad)*scale); H = int((maxy-miny+2*pad)*scale)
    pix = [[255,255,255] for _ in range(W*H)]
    def px(u,v):
        return int((u-minx+pad)*scale), int((maxy-v+pad)*scale)
    def fill(poly, color):
        if poly.is_empty: return
        gs = poly.geoms if isinstance(poly, MultiPolygon) else [poly]
        for g in gs:
            if not isinstance(g, Polygon): continue
            xs, ys = g.exterior.xy
            pts = [px(u,v) for u,v in zip(xs,ys)]
            ymin = max(0,min(p[1] for p in pts)); ymax = min(H-1,max(p[1] for p in pts))
            for yy in range(ymin, ymax+1):
                vy = maxy+pad-(yy+0.5)/scale
                xints = []
                n = len(pts)
                for i in range(n):
                    x1,y1 = pts[i]; x2,y2 = pts[(i+1)%n]
                    if (y1<=yy<y2) or (y2<=yy<y1):
                        xints.append(x1+(yy-y1)*(x2-x1)/(y2-y1))
                xints.sort()
                for k in range(0,len(xints)-1,2):
                    a=max(0,int(xints[k])); b=min(W-1,int(xints[k+1]))
                    for xx in range(a,b+1):
                        pix[yy*W+xx]=color
    fill(OUT, [235,235,235])
    cells, band, wu = build(walls, facade)
    fill(band, [120,120,120])
    if show_cells:
        import random
        random.seed(7)
        for cell,hit in label_cells(cells, labels):
            t = hit['type'] if hit else None
            col = {'living':[255,230,150],'kitchen':[255,180,120],'bedroom':[170,210,255],
                   'bathroom':[160,230,200],'corridor':[220,220,180],'storeroom':[200,180,220],
                   'dining':[255,240,180],'balcony':[210,255,210]}.get(t, [245,200,200] if t is None else [230,230,230])
            fill(cell, col)
    for t,p in CORES:
        fill(p, {'staircase':[240,120,120],'elevator':[120,120,240],'shaft':[120,200,120]}[t])
    fill(wu, [60,60,60])
    # doors as white gaps
    for d in doors:
        u,v = d['at']; wdt = d['width']
        # find wall direction: try both axes
        best=None
        for wpath,th in walls:
            ls=LineString(wpath)
            if ls.distance(Point(u,v))<0.06:
                # local direction
                dd=ls.project(Point(u,v)); p1=ls.interpolate(max(0,dd-0.1)); p2=ls.interpolate(min(ls.length,dd+0.1))
                ang=math.atan2(p2.y-p1.y,p2.x-p1.x)
                best=(ang,th); break
        if best is None: continue
        ang,th=best
        du,dv=math.cos(ang),math.sin(ang)
        nu,nv=-dv,du
        hw=wdt/2; ht=th/2+0.02
        quad=Polygon([(u-du*hw-nu*ht,v-dv*hw-nv*ht),(u+du*hw-nu*ht,v+dv*hw-nv*ht),
                      (u+du*hw+nu*ht,v+dv*hw+nv*ht),(u-du*hw+nu*ht,v-dv*hw+nv*ht)])
        fill(quad,[255,255,255])
    write_png(path,W,H,pix)
    return cells

if __name__=='__main__':
    core_verts()
