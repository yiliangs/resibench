import json, math
from shapely.geometry import Polygon, LineString, box, MultiPolygon, Point
from shapely.ops import unary_union, split
import shapely
from plan import OUT, COREU, CORES, w, f, polyA, clip, halfNE, halfSW

FAC = 0.25
K = 24.0
WW = 1.3
dh = WW/2*math.sqrt(2)
LO = K - dh   # spine SW face (u+v)
HI = K + dh   # spine NE face
U0 = 22.0     # u0/u2 split
U2 = 30.0     # u2/u3 split
U4E = 43.0    # u4 east extent
W4 = 24.0     # u4 west extent (absorbs part of stair lobby band)
WT = 0.1      # unit boundary / corridor wall thickness
IT = 0.1      # internal wall thickness

def rA(u0, v0, u1, v1):
    return polyA([(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
def rB(s0, t0, s1, t1):
    # frame B: s = u+v (NE), t = v-u (along B). rectangle in (s,t)
    # u=(s-t)/2, v=(s+t)/2
    def uv(s, t): return ((s-t)/2, (s+t)/2)
    return polyA([uv(s0, t0), uv(s1, t0), uv(s1, t1), uv(s0, t1)])

# ---- unit boundary polygons (gross, clipped to plate minus cores) ----
def unit_polys():
    u1 = clip(rA(12.5, 10.5, 26.5, 19.0).union(rA(19.3, 9.6, 26.5, 10.5)))
    u0 = clip(rA(12.5, -30, U0, 9.1).intersection(halfSW(LO)))
    u2 = clip(rA(U0, -30, U2, 9.1).intersection(halfSW(LO)))
    u3 = clip(rA(U2, -30, 41.4, 9.1).intersection(halfSW(LO)))
    u4 = clip(rA(W4, -30, U4E, 9.6).intersection(halfNE(HI)))
    u5 = clip(rA(41.4, -30, 55, 5).difference(u4))
    return [clean(p) for p in [u0, u1, u2, u3, u4, u5]]

def clean(p):
    p = p.buffer(0)
    if p.geom_type == 'Polygon':
        return p
    polys = [g for g in getattr(p, 'geoms', []) if g.geom_type == 'Polygon' and g.area > 0.05]
    return unary_union(polys) if polys else Polygon()

def boundsA(p):
    cs = []
    geoms = p.geoms if hasattr(p, 'geoms') else [p]
    for g in geoms:
        if g.geom_type != 'Polygon':
            continue
        cs += list(g.exterior.coords)
    us = [f(*c)[0] for c in cs]; vs = [f(*c)[1] for c in cs]
    return (round(min(us),1), round(max(us),1), round(min(vs),1), round(max(vs),1))

def corridor_poly():
    spine = clip(rB(LO, -60, HI, 60).intersection(rA(12.4, -30, 41.6, 25)))
    westlobby = clip(rA(12.5, 9.1, 19.3, 10.5))
    wstub = clip(rB(HI, -17.9, 27.7, -16.1))
    return clean(unary_union([spine, westlobby, wstub]))

if __name__ == '__main__':
    ups = unit_polys()
    for i, p in enumerate(ups):
        print(i, 'gross', round(p.area, 1), 'boundsA', boundsA(p), p.geom_type)
    cp = corridor_poly()
    print('corridor gross', round(cp.area, 1), 'share%', round(cp.area/OUT.area*100, 2))
    cov = unary_union(ups + [cp, COREU, OUT.difference(OUT.buffer(-FAC, join_style=2))])
    print('coverage%', round(cov.intersection(OUT).area/OUT.area*100, 2))
    print('unused', round(OUT.area - cov.intersection(OUT).area, 1))
    # render
    import render as R
    import numpy as np
    img = np.full((R.H, R.W, 3), 255, np.uint8)
    R.fill_poly(img, OUT, (240,240,240))
    cols = [(255,220,180),(180,220,255),(210,255,180),(255,190,210),(225,200,255),(255,255,160)]
    for i,p in enumerate(ups):
        R.fill_poly(img, p, cols[i])
    R.fill_poly(img, cp, (200,200,200))
    for c in CORES:
        R.fill_poly(img, c, (120,120,120))
    pts = json.load(open('input.json'))['outline']
    for i in range(len(pts)):
        R.draw_line(img, pts[i], pts[(i+1)%len(pts)], (0,0,0), 2)
    for i,p in enumerate(ups):
        c = p.representative_point()
        px,py = R.to_px((c.x,c.y)); R.draw_text(img, px-6, py-6, str(i), (0,0,0), 3)
    R.write_png('units.png', img)
    print('rendered units.png')
