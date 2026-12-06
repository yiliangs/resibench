import math, json
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from geo import *

def frame(ang, ox, oy):
    a = math.radians(ang)
    u = (math.cos(a), math.sin(a)); n = (-math.sin(a), math.cos(a))
    def P(s, t):
        return (ox + u[0]*s + n[0]*t, oy + u[1]*s + n[1]*t)
    return P
L = frame(40.0, 13.76, 0.0)
R = frame(45.0, 30.32, 11.41)

def rect(P, s0, s1, t0, t1):
    return Polygon([P(s0,t0), P(s1,t0), P(s1,t1), P(s0,t1)])

corL = rect(L, -1.0, 16.0, 10.6, 12.2)
corR = rect(R, 5.0, 21.0, 11.0, 12.63)
bend = Polygon([L(14.0,10.6), R(7.0,11.0), R(7.0,12.63), L(14.0,12.2)])
land1 = rect(L, 8.6, 13.1, 12.2, 14.3)
land2 = rect(R, 5.6, 8.08, 12.63, 14.7)
COR = unary_union([corL, corR, bend, land1, land2])

plate = OUTLINE
coreU = unary_union([Polygon(c.exterior) for c in CORES])

leftover = plate.difference(COR).difference(coreU)
SEhalf = unary_union([rect(L,-1,30,-5,11.4), rect(R,-1,30,-5,11.8),
                      Polygon([L(14,11.4), R(7,11.8), R(7,-5), L(14,-5)])])
SE = leftover.intersection(SEhalf)
NW = leftover.difference(SEhalf)

def comps(g):
    gs = list(g.geoms) if hasattr(g,'geoms') else [g]
    return sorted([p for p in gs if p.area>1], key=lambda p:-p.area)

def inv(ang, ox, oy):
    a = math.radians(ang)
    u = (math.cos(a), math.sin(a)); n = (-math.sin(a), math.cos(a))
    def st(x, y):
        dx, dy = x-ox, y-oy
        return (dx*u[0]+dy*u[1], dx*n[0]+dy*n[1])
    return st
invL = inv(40.0, 13.76, 0.0); invR = inv(45.0, 30.32, 11.41)
def frange(p, iv):
    gs = list(p.geoms) if hasattr(p,'geoms') else [p]
    ss = [iv(x,y) for g in gs for x,y in g.exterior.coords]
    return (round(min(s for s,t in ss),1), round(max(s for s,t in ss),1),
            round(min(t for s,t in ss),1), round(max(t for s,t in ss),1))

Bse = (29.6, 12.2); Bnw = (16.0, 28.0)
def halfplane(left=True):
    dx, dy = Bnw[0]-Bse[0], Bnw[1]-Bse[1]
    nx, ny = -dy, dx
    if not left: nx, ny = -nx, -ny
    big = 200
    return Polygon([Bse, Bnw, (Bnw[0]+nx*big, Bnw[1]+ny*big), (Bse[0]+nx*big, Bse[1]+ny*big)])
LEFT = halfplane(True); RIGHT = halfplane(False)
def Ls_le(s):  # halfplane L s <= s
    return Polygon([L(s-200,-10), L(s,-10), L(s,40), L(s-200,40)])
def Rs_le(s):
    return Polygon([R(s-200,-10), R(s,-10), R(s,40), R(s-200,40)])
def Rs_ge(s):
    return Polygon([R(s,-10), R(s+200,-10), R(s+200,40), R(s,40)])

A01 = 7.0
zones = {
 0: SE.intersection(LEFT).intersection(Ls_le(A01)),
 1: SE.intersection(LEFT).difference(Ls_le(A01)),
 2: NW.intersection(Ls_le(10.17)),
 3: NW.difference(Ls_le(10.17)).intersection(Rs_le(7.41)),
 4: SE.intersection(RIGHT).intersection(Rs_le(12.5)),
 5: unary_union([NW.intersection(Rs_ge(7.41)), SE.intersection(RIGHT).intersection(Rs_ge(12.5))]),
}
for u,z in zones.items():
    print(u, 'gross', round(z.area,1), 'target', INP['programme'][u]['net_area'],
          'L', frange(z,invL), 'R', frange(z,invR))
print('COR', round(COR.intersection(plate).area,1))
assigned = sum(z.area for z in zones.values())+COR.intersection(plate).area
print('assigned', round(assigned,1), 'plate', round(plate.area,1), 'leftover', round(plate.area-assigned,1))

# render strips
import view
lay = {'facade':0.3, 'walls':[], 'labels':[], 'doors':[]}
def extra(T, sc):
    out=[]
    for g,col in [(NW,(255,220,220)),(SE,(220,235,255)),(COR.intersection(plate),(210,210,210))]:
        for p in comps(g):
            pts=' '.join(f'{T(x,y)[0]:.1f},{T(x,y)[1]:.1f}' for x,y in p.exterior.coords)
            out.append(f'<polygon points="{pts}" fill="{col}" fill-opacity="0.7" stroke="#333" stroke-width="0.5"/>')
    return ''.join(out)
view.png(lay, '/home/agent/work/zones.png')
import render
# also png via view extra not supported; do svg then convert not available; instead draw png manually
from render import Canvas
minx,miny,maxx,maxy = OUTLINE.bounds; pad=1.2; sc=22
W=int((maxx-minx+2*pad)*sc); H=int((maxy-miny+2*pad)*sc)
cv=Canvas(W,H)
def T(x,y): return ((x-minx+pad)*sc,(maxy+pad-y)*sc)
zcols = [(255,200,200),(200,220,255),(200,255,200),(255,240,180),(230,200,255),(255,220,190)]
for u,z in zones.items():
    for p in comps(z):
        cv.fill_rings([[T(x,y) for x,y in r.coords] for r in [p.exterior]+list(p.interiors)], zcols[u])
for p in comps(COR.intersection(plate)):
    cv.fill_rings([[T(x,y) for x,y in r.coords] for r in [p.exterior]+list(p.interiors)], (205,205,205))
for c in CORES:
    cv.fill_rings([[T(x,y) for x,y in r.coords] for r in [Polygon(c.exterior).exterior]], (150,150,150))
cv.png('/home/agent/work/zones.png')
