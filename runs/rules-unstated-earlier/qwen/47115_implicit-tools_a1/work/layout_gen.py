import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from shapely import affinity
from collections import defaultdict

data = json.load(open('/home/agent/work/input.json'))
OUT = Polygon(data['outline'])
TH = math.atan2(-0.29, 1.0); DEG = math.degrees(TH)
COS, SIN = math.cos(TH), math.sin(TH)
def to_orig(p):
    u, v = p
    return (u*COS - v*SIN, u*SIN + v*COS)
RO = affinity.rotate(OUT, -DEG, origin=(0,0))
CORES = [affinity.rotate(Polygon(c['polygon']), -DEG, origin=(0,0)) for c in data['cores']]
FACADE = 0.3
INNER = RO.buffer(-FACADE)
USABLE = INNER.difference(unary_union(CORES))

WALLS = []; LABELS = []; DOORS = []
def W(pts, t): WALLS.append((pts, t))
def L(u, v, ty, unit=None): LABELS.append((u, v, ty, unit))
def D(u, v, w, kind): DOORS.append((u, v, w, kind))

VS = 23.7
SO, NO, NLO, NMO, WO, EO = 16.0, 31.6, 35.6, 29.2, -5.6, 61.6
C0=(17.68,22.39); E0=(19.23,20.56)
C1=(33.76,38.60); E1=(35.56,36.80)
C2=(50.05,55.00); E2=(51.83,53.12)

def build():
    WALLS.clear(); LABELS.clear(); DOORS.clear()
    # ===== MAIN BAR N/S demising + lobby south wall (gap across N2b u47.3..49.4) =====
    W([(13.65, VS), (47.3, VS)], 0.15)
    W([(49.4, VS), (55.0, VS)], 0.15)
    for (a,b,ss) in [(C0[0],C0[1],25.35),(C1[0],C1[1],25.33),(C2[0],C2[1],25.27)]:
        W([(a,ss),(b,ss)],0.2)
    W([(17.68,VS),(17.68,25.35)],0.2); W([(23.6,VS),(23.6,25.35)],0.15)
    W([(33.1,VS),(33.1,25.33)],0.15); W([(39.2,VS),(39.2,25.33)],0.15)
    W([(50.05,VS),(50.05,25.27)],0.15); W([(55.0,VS),(55.0,25.27)],0.2)
    for (ea,eb,ev0,ev1) in [(E0[0],E0[1],23.8,25.15),(E1[0],E1[1],23.81,25.14),(E2[0],E2[1],23.72,25.07)]:
        W([(ea,ev0),(eb,ev0)],0.15); W([(ea,ev0),(ea,ev1)],0.15); W([(eb,ev0),(eb,ev1)],0.15)
    W([(22.39,25.35),(23.6,25.35)],0.15)
    W([(33.1,25.33),(33.76,25.33)],0.15); W([(38.6,25.33),(39.2,25.33)],0.15)
    # lobby2 south strip for U14 eSE entrance
    W([(54.4,22.0),(54.4,VS)],0.15); W([(54.4,22.0),(55.0,22.0)],0.15)
    # ===== main demising verticals =====
    W([(22.39,SO),(22.39,VS)],0.2)
    W([(13.65,VS),(13.65,NMO)],0.2); W([(17.68,VS),(17.68,NMO)],0.2)
    W([(33.1,VS),(33.1,NO)],0.2); W([(32.6,SO),(32.6,VS)],0.2); W([(23.6,VS),(23.6,NO)],0.2)
    W([(38.6,SO),(38.6,VS)],0.2)
    W([(49.4,SO),(49.4,21.6)],0.2); W([(47.3,21.6),(49.4,21.6)],0.2); W([(47.3,21.6),(47.3,NO)],0.2)
    W([(39.2,VS),(39.2,NO)],0.2)
    W([(47.3,21.6),(50.05,21.6)],0.2); W([(50.05,21.6),(50.05,26.81)],0.2)
    W([(50.05,26.81),(50.94,26.81)],0.2); W([(50.94,26.81),(50.94,NO)],0.2)
    W([(55.0,SO),(55.0,NO)],0.2)
    # east split U8(eNE)/U14(eSE) at v=22.9
    W([(55.0,22.9),(EO,22.9)],0.15)
    # ===== LEFT BLOCK =====
    # lobby L = west wrap u-0.3..0.82 v23.5..27.9 + elevator west strip u0.82..1.42 v23.5..25.18
    W([(-0.3,23.5),(1.42,23.5)],0.15)          # lobby south wall
    W([(-0.3,23.5),(-0.3,27.9)],0.15)          # west wrap west
    W([(-0.3,27.9),(0.82,27.9)],0.15)          # west wrap north
    W([(0.82,25.18),(0.82,27.9)],0.2)          # stair west face (west wrap east)
    W([(0.82,25.18),(1.42,25.18)],0.15)        # strip north (stair south face west part)
    W([(1.42,23.5),(1.42,24.99)],0.15)         # elevator west face
    W([(1.42,24.99),(2.46,24.99)],0.15)        # elevator north face
    W([(2.46,23.5),(2.46,24.99)],0.15)         # elevator east face
    W([(1.42,23.5),(2.46,23.5)],0.15)          # elevator south face
    W([(0.82,25.18),(7.55,25.18)],0.2)         # stair L south face (lobby/LS north)
    W([(0.82,27.73),(7.55,27.73)],0.2)         # stair L north face
    W([(7.55,25.18),(7.55,27.73)],0.2)         # stair L east face
    # LN row u-4.89..4.27 v27.9..34.93 (U3)
    W([(WO,27.9),(3.3,27.9)],0.2); W([(3.3,27.9),(3.3,NLO)],0.2)
    # IM u7.55..13.65 v18.15..28.32 (U7)
    W([(7.55,SO),(7.55,25.18)],0.2); W([(7.55,27.73),(7.55,NMO)],0.2)
    W([(13.65,SO),(13.65,NMO)],0.2); W([(7.55,28.32),(13.65,28.32)],0.2)
    # LS row north wall v25.18 west part u-4.89..-0.3 (stops at lobby west wrap)
    W([(WO,25.18),(-0.3,25.18)],0.2)
    # LS-west U4 | LS-mid U9: u1.42 below elevator, u2.46 above
    W([(1.42,SO),(1.42,23.5)],0.2); W([(2.46,23.5),(2.46,25.18)],0.2)
    # LS-mid U9 | LS-east U11 at u=4.6
    W([(4.6,SO),(4.6,25.18)],0.2)
    partitions(); labels_doors()

def partitions():
    # U5 N1 (3.5,66) u23.6..33.1 v23.7..30.46 : north living+bed+bed, south kitchen/bath/hall
    W([(22.7,25.35),(22.7,NO)],0.1)
    W([(23.6,27.0),(33.1,27.0)],0.1)
    W([(28.0,27.0),(28.0,NO)],0.1); W([(30.6,27.0),(30.6,NO)],0.1)
    W([(26.6,VS),(26.6,27.0)],0.1); W([(28.6,VS),(28.6,27.0)],0.1)
    # U1 S1 (2.5,51) u22.39..32.6 v18.15..23.7
    W([(22.39,21.0),(32.6,21.0)],0.1); W([(27.4,SO),(27.4,21.0)],0.1)
    W([(26.0,21.0),(26.0,VS)],0.1); W([(29.8,21.0),(29.8,VS)],0.1)
    # U2 S2 (2.5,52) u38.6..49.4 v18.15..21.6 + u38.6..48.7 v21.6..23.7
    W([(38.6,21.0),(49.4,21.0)],0.1); W([(43.6,SO),(43.6,21.0)],0.1)
    W([(42.0,21.0),(42.0,VS)],0.1); W([(45.0,21.0),(45.0,VS)],0.1)
    # U6 N2a (2.5,58) u39.2..47.3 v23.7..30.46
    W([(38.0,25.33),(38.0,NO)],0.1)
    W([(39.2,27.0),(47.3,27.0)],0.1); W([(43.3,27.0),(43.3,NO)],0.1)
    W([(42.0,VS),(42.0,27.0)],0.1); W([(44.8,VS),(44.8,27.0)],0.1)
    # U0 west-wrap (2.5,52)
    W([(13.65,21.0),(22.39,21.0)],0.1); W([(18.0,SO),(18.0,21.0)],0.1)
    W([(17.68,21.0),(17.68,VS)],0.1); W([(20.5,21.0),(20.5,VS)],0.1)
    W([(13.65,26.5),(17.68,26.5)],0.15); W([(16.89,26.5),(16.89,NO)],0.15)
    # U8 eNE (1.5,42) u55..60.68 v22.9..30.46
    W([(55.0,26.5),(EO,26.5)],0.1); W([(58.2,22.9),(58.2,26.5)],0.1)
    # U14 eSE (1.5,26) u55..60.68 v18.15..22.9
    W([(58.2,SO),(58.2,22.9)],0.1); W([(55.0,21.7),(58.2,21.7)],0.1)
    # U11 core1-s (1.5,25) u32.6..38.6 v18.15..23.7
    W([(32.6,21.3),(38.6,21.3)],0.1); W([(36.3,21.3),(36.3,VS)],0.1)
    # U12 core2-s (1.5,26) u49.4..55.0 v18.15..23.7
    W([(49.4,21.3),(55.0,21.3)],0.1); W([(52.3,21.3),(52.3,VS)],0.1)
    # U13 N2b (1.5,25) u47.3..50.05 v21.6..30.46
    W([(47.3,26.5),(50.05,26.5)],0.1); W([(47.3,23.6),(50.05,23.6)],0.1)
    # U3 LN (2.5,53) u-4.89..3.3 v27.9..34.93
    W([(WO,31.4),(3.3,31.4)],0.1); W([(0.0,31.4),(0.0,NLO)],0.1)
    W([(-1.5,27.9),(-1.5,31.4)],0.1); W([(1.5,27.9),(1.5,31.4)],0.1)
    # U7 IM (2.5,53) u7.55..13.65 v18.15..28.32
    W([(7.55,21.3),(13.65,21.3)],0.1); W([(7.55,26.0),(13.65,26.0)],0.1)
    W([(9.0,21.3),(9.0,26.0)],0.1); W([(11.3,21.3),(11.3,26.0)],0.1)
    # U4 LS-west (2.5,53) u-4.89..1.42 v18.21..23.5 + west strip u-4.89..-0.3 v23.5..27.8
    W([(WO,21.0),(1.42,21.0)],0.1); W([(-1.5,SO),(-1.5,21.0)],0.1)
    W([(-1.5,21.0),(-1.5,25.18)],0.1); W([(-0.3,21.0),(-0.3,23.5)],0.1)
    # U9 LS-mid (1.5,24) u1.42..4.6 v18.21..23.5 + u2.46..4.6 v23.5..25.18 (elevator hole NW)
    W([(1.42,21.8),(4.6,21.8)],0.1); W([(3.0,21.8),(3.0,25.18)],0.1)
    # U11 LS-east (1.5,25) u4.6..7.55 v18.21..25.18
    W([(4.6,21.8),(7.55,21.8)],0.1); W([(6.0,21.8),(6.0,25.18)],0.1)

def labels_doors():
    L(18.3,24.5,'corridor'); D(18.3,25.35,1.0,'room')
    L(34.0,24.5,'corridor'); D(35.0,25.33,1.0,'room')
    L(50.5,24.5,'corridor'); D(50.8,25.27,1.0,'room'); D(54.7,23.7,0.9,'room'); L(54.7,22.8,'corridor')
    L(0.2,26.0,'corridor'); D(0.82,26.5,1.0,'room')   # lobby L west wrap -> stair L
    D(1.42,24.2,0.9,'room')                            # lobby L strip -> elevator
    # U5 N1
    L(25.8,28.7,'living',5); L(29.3,28.7,'bedroom',5); L(31.85,28.7,'bedroom',5)
    L(25.1,25.3,'kitchen',5); L(27.6,25.3,'bathroom',5); L(30.8,25.3,'corridor',5)
    L(23.1,28.5,'storeroom',5)
    D(23.6,24.5,0.95,'entrance')
    D(25.8,27.0,0.8,'room'); D(29.3,27.0,0.8,'room'); D(31.85,27.0,0.8,'room'); D(25.1,27.0,0.8,'room'); D(27.6,27.0,0.8,'room'); D(23.6,28.5,0.8,'room')
    D(26.6,25.3,0.8,'room'); D(28.6,25.3,0.8,'room')
    # U1 S1
    L(24.9,19.6,'living',1); L(30.2,19.6,'bedroom',1)
    L(24.2,22.3,'kitchen',1); L(27.5,22.3,'bathroom',1); L(31.0,22.3,'corridor',1)
    D(23.0,23.7,0.95,'entrance')
    D(24.9,21.0,0.8,'room'); D(30.2,21.0,0.8,'room'); D(24.2,21.0,0.8,'room'); D(27.5,21.0,0.8,'room')
    D(26.0,22.3,0.8,'room'); D(29.8,22.3,0.8,'room')
    # U2 S2
    L(41.1,19.6,'living',2); L(46.1,19.6,'bedroom',2)
    L(40.3,22.3,'kitchen',2); L(43.5,22.3,'bathroom',2); L(46.8,22.3,'corridor',2)
    D(38.9,23.7,0.95,'entrance')
    D(41.1,21.0,0.8,'room'); D(46.1,21.0,0.8,'room'); D(40.3,21.0,0.8,'room'); D(43.5,21.0,0.8,'room')
    D(42.0,22.3,0.8,'room'); D(45.0,22.3,0.8,'room')
    # U6 N2a
    L(41.2,28.7,'living',6); L(45.3,28.7,'bedroom',6)
    L(40.6,25.3,'kitchen',6); L(43.4,25.3,'bathroom',6); L(46.0,25.3,'corridor',6)
    L(38.6,28.5,'storeroom',6)
    D(39.2,24.5,0.95,'entrance')
    D(41.2,27.0,0.8,'room'); D(45.3,27.0,0.8,'room'); D(40.6,27.0,0.8,'room'); D(43.4,27.0,0.8,'room'); D(39.2,28.5,0.8,'room')
    D(42.0,25.3,0.8,'room'); D(44.8,25.3,0.8,'room')
    # U0 west-wrap
    L(15.8,19.6,'living',0); L(20.2,19.6,'bedroom',0)
    L(15.6,22.3,'kitchen',0); L(19.0,22.3,'bathroom',0); L(21.5,22.3,'corridor',0)
    L(15.6,25.0,'storeroom',0)
    D(21.5,23.7,0.95,'entrance')
    D(15.8,21.0,0.8,'room'); D(20.2,21.0,0.8,'room'); D(15.6,21.0,0.8,'room'); D(19.0,21.0,0.8,'room'); D(15.6,23.7,0.8,'room')
    D(17.68,22.3,0.8,'room'); D(20.5,22.3,0.8,'room')
    # U8 eNE
    L(56.6,28.5,'living',8); L(59.4,24.5,'kitchen',8); L(56.6,24.5,'bathroom',8)
    D(55.0,24.5,0.95,'entrance')
    D(56.6,26.5,0.8,'room'); D(59.4,26.5,0.8,'room')
    # U14 eSE
    L(56.6,19.7,'living',14); L(59.4,20.3,'kitchen',14); L(56.6,22.3,'bathroom',14)
    D(55.0,22.5,0.95,'entrance')
    D(58.2,20.3,0.8,'room'); D(56.6,21.7,0.8,'room')
    # U10 core1-s
    L(34.7,19.7,'living',10); L(37.4,22.5,'kitchen',10); L(34.7,22.5,'bathroom',10)
    D(35.0,23.7,0.95,'entrance')
    D(34.7,21.3,0.8,'room'); D(37.4,21.3,0.8,'room')
    # U12 core2-s
    L(50.8,19.7,'living',12); L(53.3,22.5,'kitchen',12); L(50.8,22.5,'bathroom',12)
    D(50.8,23.7,0.95,'entrance')
    D(50.8,21.3,0.8,'room'); D(53.3,21.3,0.8,'room')
    # U13 N2b
    L(48.7,28.5,'living',13); L(48.7,25.0,'kitchen',13); L(48.7,22.6,'bathroom',13)
    D(50.05,24.5,0.95,'entrance')
    D(48.7,26.5,0.8,'room'); D(48.7,23.6,0.8,'room')
    # U3 LN
    L(-2.4,33.2,'living',3); L(2.1,33.2,'bedroom',3)
    L(-3.2,29.6,'kitchen',3); L(0.0,29.6,'bathroom',3); L(2.9,29.6,'corridor',3)
    D(0.2,27.9,0.95,'entrance')
    D(-2.4,31.4,0.8,'room'); D(2.1,31.4,0.8,'room'); D(-3.2,31.4,0.8,'room'); D(0.5,31.4,0.8,'room')
    D(-1.5,29.6,0.8,'room'); D(1.5,29.6,0.8,'room')
    # U7 IM
    L(10.6,20.3,'living',7); L(10.6,26.9,'bedroom',7)
    L(10.1,24.0,'kitchen',7); L(12.5,24.0,'bathroom',7); L(8.2,24.0,'corridor',7)
    D(7.55,25.35,0.95,'entrance')
    D(10.6,21.3,0.8,'room'); D(10.6,26.0,0.8,'room'); D(9.0,24.0,0.8,'room'); D(11.3,24.0,0.8,'room')
    # U4 LS-west
    L(-3.2,19.6,'living',4); L(0.4,19.6,'bedroom',4)
    L(-3.2,22.3,'kitchen',4); L(-1.0,22.3,'bathroom',4); L(1.3,22.3,'corridor',4)
    L(-2.5,26.5,'storeroom',4)
    D(0.5,23.5,0.95,'entrance')
    D(-3.2,21.0,0.8,'room'); D(0.4,21.0,0.8,'room'); D(-2.5,25.18,0.8,'room')
    D(-1.5,22.3,0.8,'room'); D(-0.3,22.3,0.8,'room')
    # U9 LS-mid
    L(3.0,19.8,'living',9); L(2.2,22.5,'kitchen',9); L(3.8,23.5,'bathroom',9)
    D(3.5,25.18,0.95,'entrance')
    D(3.8,21.8,0.8,'room'); D(2.2,21.8,0.8,'room')
    # U11 LS-east
    L(6.0,19.8,'living',11); L(5.3,23.5,'kitchen',11); L(6.8,23.5,'bathroom',11)
    D(6.5,25.18,0.95,'entrance')
    D(6.5,21.8,0.8,'room'); D(5.3,21.8,0.8,'room')

def wall_poly(pts, t):
    return LineString(pts).buffer(t/2, cap_style=2, join_style=2)

def compute():
    wp = [wall_poly(p,t) for p,t in WALLS if t>0]
    blocked = unary_union(wp) if wp else Polygon()
    free = USABLE.difference(blocked)
    polys = [g for g in (free.geoms if free.geom_type=='MultiPolygon' else [free]) if g.area>0.05]
    res = []
    for (u,v,ty,un) in LABELS:
        pt = Point(u,v)
        hit = [p for p in polys if p.contains(pt)]
        res.append((ty,un,hit[0].area if hit else 0.0,hit[0] if hit else None))
    return polys, res

def report():
    polys, res = compute()
    net = defaultdict(float); rooms = defaultdict(list)
    for ty,un,a,p in res:
        if un is not None:
            net[un]+=a; rooms[un].append((ty,round(a,2)))
        else:
            print('PUBLIC',ty,round(a,2))
    prog = {u['unit_index']:u for u in data['programme']}
    tot=0
    for un in sorted(net):
        tgt=prog[un]['net_area']; tot+=net[un]
        print('U%2d net %6.2f tgt %3d err %+5.1f%% %s'%(un,net[un],tgt,100*(net[un]-tgt)/tgt,rooms[un]))
    print('total %.2f / 632 ; spaces %d labels %d'%(tot,len(polys),len(res)))
    print('unlabeled %.2f'%(sum(p.area for p in polys)-sum(a for _,_,a,_ in res)))

def draw(fname):
    polys, res = compute()
    lab={}
    for ty,un,a,p in res:
        if p is not None: lab[id(p)]=(ty,un)
    minx,miny,maxx,maxy=RO.bounds; pad=1.0
    minx-=pad;miny-=pad;maxx+=pad;maxy+=pad
    w=1800;h=int(w*(maxy-miny)/(maxx-minx))
    def T(p):
        x,y=p; return ((x-minx)/(maxx-minx)*w, h-(y-miny)/(maxy-miny)*h)
    import colorsys
    parts=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" style="background:white">']
    def poly(p,fill,stroke='#333',sw=0.6,op=0.7):
        pts=' '.join('%.1f,%.1f'%T(q) for q in p.exterior.coords)
        parts.append(f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" opacity="{op}"/>')
    poly(RO,'#eee',op=1)
    for p in polys:
        if id(p) in lab:
            ty,un=lab[id(p)]
            col='#999' if un is None else '#%02x%02x%02x'%tuple(int(c*255) for c in colorsys.hsv_to_rgb((un*0.61)%1.0,0.45,0.95))
        else: col='#ffcccc'
        poly(p,col)
    for c in CORES: poly(c,'#444',op=1)
    for (u,v,ty,un) in LABELS:
        x,y=T((u,v)); s=ty[:4]+(str(un) if un is not None else 'P')
        parts.append(f'<text x="{x:.0f}" y="{y:.0f}" font-size="9" text-anchor="middle">{s}</text>')
    for (u,v,wd,kind) in DOORS:
        x,y=T((u,v)); parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3" fill="{"red" if kind=="entrance" else "blue"}"/>')
    parts.append('</svg>'); open(fname,'w').write('\n'.join(parts))

def check():
    polys, res = compute()
    # index polys
    idx = {id(p): i for i, p in enumerate(polys)}
    lab = {}
    for ty, un, a, p in res:
        if p is not None:
            lab[id(p)] = (ty, un)
    # adjacency via doors: a door at (u,v) width w connects the two polys on either side
    # determine wall orientation by nearest wall segment
    import numpy as np
    def door_side(u, v, w):
        pt = Point(u, v)
        # find which wall contains pt
        best = None; bd = 1e9
        for pts, t in WALLS:
            if t == 0:
                continue
            ls = LineString(pts)
            d = ls.distance(pt)
            if d < bd:
                bd = d; best = (pts, t)
        if best is None or bd > 0.3:
            return None
        pts, t = best
        # direction: use segment nearest pt
        segs = list(zip(pts[:-1], pts[1:]))
        sd = min(segs, key=lambda s: LineString(s).distance(pt))
        (x1, y1), (x2, y2) = sd
        dx, dy = x2-x1, y2-y1
        L = math.hypot(dx, dy) or 1
        dx, dy = dx/L, dy/L
        # normal
        nx, ny = -dy, dx
        off = t/2 + 0.15
        a = Point(u+nx*off, v+ny*off); b = Point(u-nx*off, v-ny*off)
        pa = [p for p in polys if p.contains(a)]
        pb = [p for p in polys if p.contains(b)]
        return (pa[0] if pa else None, pb[0] if pb else None)
    adj = defaultdict(set)
    door_ok = 0; door_bad = []
    for (u, v, w, k) in DOORS:
        sides = door_side(u, v, w)
        if sides and sides[0] is not None and sides[1] is not None and sides[0] is not sides[1]:
            i, j = idx[id(sides[0])], idx[id(sides[1])]
            adj[i].add(j); adj[j].add(i); door_ok += 1
        else:
            door_bad.append((u, v, k))
    print('doors ok %d / %d ; bad %s' % (door_ok, len(DOORS), door_bad))
    # unit room counts
    prog = {u['unit_index']: u for u in data['programme']}
    cnt = defaultdict(lambda: defaultdict(int))
    for ty, un, a, p in res:
        if un is not None:
            cnt[un][ty] += 1
    for un in sorted(prog):
        r = prog[un]['rooms']
        need_bed = int(r - 0.5) - 1  # living counts 1, kitchen 0.5
        c = cnt[un]
        ok = c['living'] >= 1 and c['kitchen'] >= 1 and c['bedroom'] >= need_bed and c['bathroom'] >= 1
        print('U%2d rooms %.1f living %d bed %d kitchen %d bath %d %s' % (un, r, c['living'], c['bedroom'], c['kitchen'], c['bathroom'], 'OK' if ok else 'CHECK'))
    # connectivity: each unit's rooms connected via doors; entrance connects unit to public corridor or core
    # build graph nodes = polys; check each unit has entrance door touching a public corridor poly or core-adjacent
    pub = [i for i, p in enumerate(polys) if lab.get(id(p), (None, None))[1] is None and lab.get(id(p), ('',))[0] == 'corridor']
    # entrance reachability: for each unit, BFS from its entrance door
    entrance_units = defaultdict(list)
    for (u, v, w, k) in DOORS:
        if k == 'entrance':
            sides = door_side(u, v, w)
            if sides:
                for s in sides:
                    if s is not None and id(s) in lab:
                        ty, un = lab[id(s)]
                        if un is not None:
                            entrance_units[un].append((u, v))
    missing_ent = [un for un in prog if un not in entrance_units]
    print('units missing entrance:', missing_ent)
    # check entrance connects to public corridor
    for un in prog:
        connected_public = False
        for (u, v) in entrance_units.get(un, []):
            sides = door_side(u, v, 0.95)
            if sides:
                for s in sides:
                    if s is not None and id(s) in lab:
                        ty, uu = lab[id(s)]
                        if uu is None and ty == 'corridor':
                            connected_public = True
        if not connected_public:
            print('U%2d entrance NOT to public corridor (may be direct to stair)' % un)

def clip_path(pts):
    # keep portion of wall inside the outline (end at facade outer face)
    line = LineString(pts)
    inter = line.intersection(RO)
    if inter.is_empty:
        return pts
    if inter.geom_type == 'LineString':
        return list(inter.coords)
    if inter.geom_type == 'MultiLineString':
        longest = max(inter.geoms, key=lambda g: g.length)
        return list(longest.coords)
    return pts

def emit(fname):
    walls=[]
    for pts,t in WALLS:
        cp = clip_path(pts)
        walls.append({"path":[[round(x,2),round(y,2)] for x,y in (to_orig(p) for p in cp)],"thickness":t})
    labels=[{"at":[round(x,2),round(y,2)],"type":ty,**({"unit":un} if un is not None else {})} for (u,v,ty,un) in LABELS for x,y in [to_orig((u,v))]]
    doors=[{"at":[round(x,2),round(y,2)],"width":wd,"kind":k} for (u,v,wd,k) in DOORS for x,y in [to_orig((u,v))]]
    json.dump({"facade":FACADE,"walls":walls,"labels":labels,"doors":doors}, open(fname,'w'))

if __name__=='__main__':
    build(); report(); check(); draw('/home/agent/work/layout.svg'); emit('/home/agent/work/layout.json')
