import json, math, sys
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
d = json.load(open('/tmp/in.json'))
A = math.radians(55); C, S = math.cos(A), math.sin(A); O = (12.34, 0.0)
def toG(u, v): return (round(O[0] + u*C - v*S, 2), round(O[1] + u*S + v*C, 2))
def toL(x, y): x -= O[0]; y -= O[1]; return (x*C + y*S, -x*S + y*C)
outline = Polygon(d['outline'])
FAC = 0.4
facline = outline.buffer(-FAC/2, join_style=2).exterior
MID = 35.42
walls = []; zero = []; labels = []; doors = []

def side(mir):
    f = (lambda u: MID - u) if mir else (lambda u: u)
    return f

def half(mir, units, core):
    f = side(mir)
    sw, se, lw, le, cs, cn, ls = core
    def W(pts, t, ext=(False, False)):
        P = [toG(f(u), v) for u, v in pts]
        walls.append(dict(path=P, t=t, ext=ext))
    def Z(pts, ext=(False, False)):
        P = [toG(f(u), v) for u, v in pts]
        walls.append(dict(path=P, t=0, ext=ext))
    def Lb(u, v, ty, un=None):
        labels.append(dict(at=list(toG(f(u), v)), type=ty, **({} if un is None else {'unit': un})))
    def D(u, v, w, k='room'):
        doors.append(dict(at=list(toG(f(u), v)), width=w, kind=k))
    nw, sw_, m = units
    TP, TC, TI = 0.25, 0.25, 0.12
    c1 = cs - TC/2 + 0.005          # core south wall / NW-SW party
    c2 = sw - TC/2 + 0.005          # stair west wall
    c3 = cn + TC/2 - 0.005          # stair north wall
    LW = 10.0                      # lobby west wall
    NB = 10.9                      # north band line
    UM = P['um']                      # middle unit wall
    SPLIT = c1 + P['dsplit']
    W([(-5, SPLIT), (c2, SPLIT)], TP, (True, False)) if SPLIT != c1 else None
    W([(c2 if SPLIT != c1 else -5, c1), (UM, c1)], TC, (SPLIT == c1, False))
    W([(c2, SPLIT if SPLIT < c1 else c1), (c2, c3)], TC)
    W([(c2, c3), (LW, c3)], TC)
    W([(LW, cn), (LW, NB + TP/2)], TP)
    W([(LW, NB), (UM, NB)], TP)
    W([(P['k'], NB), (LW, NB)], TI)
    Z([(-5, NB), (P['k'], NB)], (True, False))
    Z([(c2, c3), (c2, NB)])
    for u in (P['k'], P['b1'], P['b2']):
        W([(u, NB), (u, 30)], TI, (False, True))
    W([(UM, -5), (UM, 30)], TP, (True, True))
    W([((se+lw)/2, ls), ((se+lw)/2, cn)], (lw-se)+0.01)
    # SW
    W([(P['s1'], -5), (P['s1'], SPLIT)], TI, (True, False))
    W([(P['s2'], -5), (P['s2'], c1)], TI, (True, False))
    W([(P['s2'], P['s3']), (UM, P['s3'])], TI)
    W([(P['s4'], P['s3']), (P['s4'], c1)], TI)
    Z([(P['kw'], P['kv']), (P['s2'], P['kv'])])
    Z([(P['kw'], P['kv']), (P['kw'], c1)])
    # M
    MV1, MV2, MU, MV3 = P['m1'], P['m2'], P['mu'], P['m3']
    Z([(UM, MV1), (17.71 if not mir else MID-17.71, MV1)])
    W([(MU, MV2), (MID/2, MV2)], TI)
    Z([(UM, MV2), (MU, MV2)])
    W([(MU, MV2), (MU, MV3)], TI)
    Z([(UM, MV2), (MU, MV2)]) if False else None
    W([(UM, MV3), (MID/2, MV3)], TI)
    # labels
    Lb(2.0, 8.5, 'living', nw); Lb(1.8, 12.8, 'kitchen', nw); Lb(7.5, 10.0, 'corridor', nw)
    Lb((P['k']+P['b1'])/2, 12.8, 'bedroom', nw); Lb((P['b1']+P['b2'])/2, 12.8, 'bathroom', nw)
    Lb((P['b2']+UM)/2, 12.8, 'bedroom', nw)
    Lb(12.0, 9.9, 'corridor'); 
    Lb(P['s1']/2, 3.0, 'bedroom', sw_); Lb((P['s1']+P['kw'])/2, 2.5, 'living', sw_)
    Lb((P['kw']+P['s2'])/2, (P['kv']+c1)/2, 'kitchen', sw_)
    Lb((P['s2']+P['s4'])/2, (P['s3']+c1)/2, 'corridor', sw_); Lb((P['s4']+UM)/2, (P['s3']+c1)/2, 'bathroom', sw_)
    Lb((P['s2']+UM)/2, 1.8, 'bedroom', sw_)
    Lb(15.9, 2.5, 'living', m); Lb(15.9, (MV1+MV2)/2, 'kitchen', m)
    Lb((UM+MU)/2, (MV2+MV3)/2, 'corridor', m); Lb((MU+17.71)/2, (MV2+MV3)/2, 'bathroom', m)
    Lb(15.9, 12.8, 'bedroom', m)
    # doors
    D(LW, (cn + NB)/2 - 0.1, 1.0, 'entrance')                 # NW entrance
    D(P['s2'] + 0.85 if False else (P['s2']+P['s4'])/2 + 0.05, c1, 1.0, 'entrance') if False else None
    D(P['ent_sw'], c1, 1.0, 'entrance')
    D(UM, 9.9, 1.0, 'entrance')
    D((c2 + P['b1'])/2 + 0.2 if False else (P['k'] + P['b1'])/2 + 1.0, NB, 0.8)   # bed1
    D((P['b1'] + P['b2'])/2 + 0.3, NB, 0.8)  # bath
    D((P['b2'] + LW)/2, NB, 0.8)            # bed2
    D(P['s1'], 4.6, 0.9)                     # sw bed1 from living
    D(P['s2'], (P['s3']+c1)/2, 0.9)          # hall->living
    D((P['s2']+P['s4'])/2, P['s3'], 0.8)     # bed2
    D(P['s4'], (P['s3']+c1)/2 - 0.3, 0.8)    # bath
    D(MU, (MV2+MV3)/2 - 0.5, 0.8)            # M bath
    D((UM+MU)/2, MV3, 0.8)                   # M bedroom

P = dict(dsplit=0.0, k=3.6, b1=6.9, b2=8.9, s1=3.6, s2=10.4, s3=3.4, s4=12.0, kw=7.4, kv=3.6,
         m1=4.8, m2=7.4, mu=15.6, m3=10.6, ent_sw=11.35, um=14.1)
if len(sys.argv) > 1: P.update(json.loads(sys.argv[1]))
coreA = (5.88, 10.77, 10.95, 12.24, 6.25, 9.05, 7.65)
coreB = (MID-29.56, MID-24.64, MID-24.46, MID-23.16, 6.255, 9.045, 7.655)
half(False, (0, 1, 4), coreA)
PB = dict(P); P0 = P; P = PB
half(True, (3, 2, 5), coreB)
P = P0
walls.append(dict(path=[toG(17.71, -5), toG(17.71, 30)], t=0.25, ext=(True, True)))

# clip extended ends to facade centreline
inner = Polygon(facline)
out_walls = []
for w in walls:
    pts = [list(p) for p in w['path']]
    ls_ = LineString(pts)
    if any(w['ext']):
        cl = ls_.intersection(inner)
        if cl.geom_type != 'LineString':
            cl = max(cl.geoms, key=lambda g: g.length)
        pts = [[round(x, 2), round(y, 2)] for x, y in cl.coords]
    out_walls.append({'path': pts, 'thickness': round(w['t'], 3)})
out = {'facade': FAC, 'walls': out_walls, 'labels': labels, 'doors': doors}
json.dump(out, open('/home/agent/work/layout.json', 'w'))
