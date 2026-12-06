import sys, math, json
sys.path.insert(0, '/home/agent/work/dev')
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box, MultiPolygon
from shapely.ops import unary_union, polygonize, transform as sh_transform
from geom import outline, cores, DATA
from raster import Canvas

SCALE = 20
minx, miny, maxx, maxy = outline.bounds
W = int((maxx-minx)*SCALE)+40; H = int((maxy-miny)*SCALE)+40
def T(p): return (int(round((p[0]-minx)*SCALE+20)), int(round(H-((p[1]-miny)*SCALE+20))))
def PX(g):
    return sh_transform(lambda x, y, z=None: ((x-minx)*SCALE+20, H-((y-miny)*SCALE+20)), g)

UNIT_COLORS = [(228,26,28),(55,126,184),(77,175,74),(152,78,163),(255,127,0),(166,86,40)]

def render(layout_path, out_path, show_areas=True):
    L = json.load(open(layout_path))
    fac = L['facade']
    facade_band = outline.difference(outline.buffer(-fac))
    wall_polys = []
    for w in L['walls']:
        if w['thickness'] > 0:
            ln = LineString(w['path'])
            wall_polys.append(ln.buffer(w['thickness']/2, cap_style=1, join_style=1))
    walls_u = unary_union(wall_polys) if wall_polys else Polygon()
    cores_u = unary_union(cores)
    interior = outline.buffer(-fac)
    free = interior.difference(walls_u).difference(cores_u)
    spaces = [g for g in (free.geoms if hasattr(free,'geoms') else [free]) if g.area > 0.05]
    cv = Canvas(W, H)
    for gx in range(0, int(maxx)+1, 5):
        cv.line(T((gx,0)), T((gx,maxy)), (230,230,230))
        cv.text(T((gx,0))[0]+2, H-14, str(gx), (120,120,120))
    for gy in range(0, int(maxy)+1, 5):
        cv.line(T((0,gy)), T((maxx,gy)), (230,230,230))
        cv.text(2, T((0,gy))[1]-8, str(gy), (120,120,120))
    cv.shapely(PX(outline), (245,245,220))
    cv.shapely(PX(facade_band), (60,60,60))
    cv.shapely(PX(cores_u), (150,150,150))
    labels = L['labels']
    for sp in spaces:
        lab = None
        for lb in labels:
            if sp.contains(Point(lb['at'])):
                lab = lb; break
        if lab is None:
            col = (255,200,200); txt = '?'
        elif lab['type'] == 'corridor' and 'unit' not in lab:
            col = (255,255,140); txt = 'PUB'
        else:
            u = lab.get('unit', 0)
            base = UNIT_COLORS[u % len(UNIT_COLORS)]
            col = tuple(min(255, c+120) for c in base)
            txt = f"U{u} {lab['type'][:4].upper()}"
        cv.shapely(PX(sp), col)
        c = sp.representative_point()
        px, py = T(c.coords[0])
        cv.text(px-20, py-10, txt, (0,0,0))
        if show_areas:
            cv.text(px-20, py+2, f'{sp.area:.1f}', (0,0,0))
    cv.shapely(PX(walls_u), (0,0,0))
    for w in L['walls']:
        if w['thickness'] == 0:
            pts = w['path']
            for a,b in zip(pts, pts[1:]):
                cv.line(T(a), T(b), (0,150,0), 1)
    for d in L['doors']:
        px, py = T(d['at'])
        col = (200,0,200) if d['kind']=='entrance' else (0,120,255)
        r = 4
        for dx in range(-r, r+1):
            for dy in range(-r, r+1):
                if dx*dx+dy*dy <= r*r: cv.px(px+dx, py+dy, col)
    cv.shapely(PX(outline.boundary.buffer(0.05)), (0,0,0))
    cv.save(out_path)
    return spaces, labels

if __name__ == '__main__':
    if len(sys.argv) > 1:
        render(sys.argv[1], sys.argv[2] if len(sys.argv)>2 else '/home/agent/work/dev/plan.png')
    else:
        cv = Canvas(W,H)
        for gx in range(0, int(maxx)+1, 5):
            cv.line(T((gx,0)), T((gx,maxy)), (220,220,220))
            cv.text(T((gx,0))[0]+2, H-14, str(gx), (100,100,100))
        for gy in range(0, int(maxy)+1, 5):
            cv.line(T((0,gy)), T((maxx,gy)), (220,220,220))
            cv.text(2, T((0,gy))[1]-8, str(gy), (100,100,100))
        cv.shapely(PX(outline), (245,245,220))
        cv.shapely(PX(unary_union(cores)), (150,150,150))
        cv.shapely(PX(outline.boundary.buffer(0.06)), (0,0,0))
        cv.save('/home/agent/work/dev/base.png')
    print('rendered')
