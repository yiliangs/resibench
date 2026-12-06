import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

DATA = json.load(open('/home/agent/work/input.json'))
OUTLINE = Polygon(DATA['outline'])
CORES = []
for c in DATA['cores']:
    p = c['polygon']
    if isinstance(p, dict):
        CORES.append(Polygon(p['exterior'], p.get('holes', [])))
    else:
        CORES.append(Polygon(p))

TAN = 0.1737
TH = math.atan(TAN)
C, S = math.cos(TH), math.sin(TH)

def xy(s, t):
    return (s * C + t * S, -s * S + t * C)

def st(x, y):
    return (x * C - y * S, x * S + y * C)

FAC = 0.25

P = dict(
    b1=10.40,   # U1 / U0 strip demising
    b2=20.50,   # U0 / U2 demising
    b4=36.82,   # U3 / U5 demising
    cAB=17.69,  # corridor wall centre, zone A-B
    cBC=16.63,  # corridor wall centre, zone B-C
    cR=20.85,   # corridor wall centre, right end
)

def build(P):
    b1, b2, b4 = P['b1'], P['b2'], P['b4']
    cAB, cBC, cR = P['cAB'], P['cBC'], P['cR']
    walls = []
    def W(pts, th):
        walls.append((pts, th))

    # corridor south wall
    W([(-1.9,20.98),(3.40,20.98),(3.40,19.14),(7.75,19.14),(7.75,17.93),
       (12.01,17.93),(12.01,cAB),(25.88,cAB),(25.88,17.93),
       (30.14,17.93),(30.14,cBC),(43.95,cBC),(43.95,17.93),
       (48.20,17.93),(48.20,19.14),(52.02,19.14),(52.02,19.99),
       (52.64,19.99),(52.64,cR),(58.0,cR)], 0.12)

    # ---- core A ----
    W([(7.75,14.62),(12.01,14.62)], 0.12)
    W([(7.77,14.62),(7.77,16.15)], 0.12)
    W([(7.83,16.15),(8.32,16.15)], 0.12)
    W([(8.32,14.62),(8.32,16.33)], 0.12)
    W([(7.82,16.24),(9.24,16.24)], 0.18)
    W([(7.82,16.33),(9.24,16.33)], 0.12)
    W([(7.82,16.33),(7.82,17.67)], 0.12)
    W([(9.35,14.62),(9.35,17.85)], 0.22)
    W([(7.82,17.77),(9.24,17.77)], 0.20)
    W([(12.01,14.62),(12.01,17.93)], 0.15)
    W([(7.75,10.0),(7.75,19.14)], 0.12)
    # ---- core B ----
    W([(25.88,14.68),(28.44,14.68)], 0.12)
    W([(25.88,10.0),(25.88,17.85)], 0.12)
    W([(28.44,14.68),(28.44,17.85)], 0.12)
    W([(28.44,14.68),(30.10,14.68)], 0.12)
    W([(29.61,14.68),(29.61,16.36)], 0.12)
    W([(29.61,14.75),(30.10,14.75)], 0.12)
    W([(29.61,16.16),(30.10,16.16)], 0.12)
    W([(29.61,16.26),(30.08,16.26)], 0.20)
    W([(28.44,16.36),(30.08,16.36)], 0.12)
    W([(28.555,16.36),(28.555,17.69)], 0.23)
    W([(28.67,17.77),(30.08,17.77)], 0.20)
    W([(30.14,10.0),(30.14,17.93)], 0.20)
    # ---- core C ----
    W([(43.95,14.65),(47.70,14.65),(47.70,14.55),(48.20,14.55)], 0.12)
    W([(43.95,10.0),(43.95,17.93)], 0.12)
    W([(46.53,14.65),(46.53,17.82)], 0.12)
    W([(47.70,14.55),(47.70,15.45)], 0.12)
    W([(47.70,15.45),(48.20,15.45)], 0.12)
    W([(48.20,14.55),(48.20,15.45)], 0.12)
    W([(46.53,16.34),(48.19,16.34)], 0.12)
    W([(46.76,16.34),(46.76,17.68)], 0.12)
    W([(46.645,16.34),(46.645,17.68)], 0.23)
    W([(46.76,17.77),(48.19,17.77)], 0.20)
    W([(48.19,15.45),(48.19,17.93)], 0.12)
    W([(48.20,10.0),(48.20,14.65)], 0.12)
    # ---- demising ----
    W([(b1,10.0),(b1,14.62)], 0.20)
    W([(b2,10.0),(b2,cAB)], 0.20)
    W([(28.44,10.0),(28.44,14.68)], 0.20)
    W([(b4,10.0),(b4,cBC)], 0.20)
    W([(45.50,10.0),(45.50,14.65)], 0.20)

    # ---- U1 internal ----
    W([(3.30,10.0),(3.30,16.00)], 0.12)
    W([(-1.6,16.00),(3.30,16.00)], 0.0)
    W([(1.60,16.00),(1.60,20.98)], 0.0)
    W([(3.30,14.60),(6.75,14.60)], 0.12)
    W([(3.30,16.00),(6.75,16.00)], 0.12)
    W([(6.75,10.0),(6.75,14.60)], 0.12)
    W([(6.75,16.00),(6.75,19.14)], 0.12)
    W([(3.30,16.00),(3.30,19.14)], 0.12)
    # ---- U0 internal ----
    W([(13.60,10.0),(13.60,14.64)], 0.12)
    W([(15.30,10.0),(15.30,cAB)], 0.12)
    W([(12.01,14.64),(15.30,14.64)], 0.12)
    W([(15.30,16.00),(b2,16.00)], 0.0)
    # ---- U2 internal ----
    W([(23.90,10.0),(23.90,cAB)], 0.12)
    W([(23.90,13.60),(25.88,13.60)], 0.12)
    W([(b2,15.80),(23.90,15.80)], 0.0)
    # ---- U3 internal ----
    W([(32.30,13.80),(32.30,cBC)], 0.12)
    W([(30.14,13.80),(33.30,13.80)], 0.12)
    W([(33.30,10.0),(33.30,13.80)], 0.12)
    W([(32.30,15.20),(b4,15.20)], 0.0)
    # ---- U5 internal ----
    W([(40.80,10.0),(40.80,cBC)], 0.12)
    W([(40.80,13.80),(43.95,13.80)], 0.12)
    W([(b4,15.00),(40.80,15.00)], 0.0)
    # ---- U4 internal ----
    W([(48.20,14.90),(51.40,14.90)], 0.0)
    W([(51.40,14.90),(57.6,14.90)], 0.12)
    W([(51.40,14.90),(51.40,19.14)], 0.12)
    W([(52.64,17.60),(52.64,21.2)], 0.12)
    W([(55.20,14.90),(55.20,21.2)], 0.12)
    W([(52.64,17.60),(55.20,17.60)], 0.12)
    W([(55.20,10.0),(55.20,14.90)], 0.0)

    labels = []
    def L(s, t, typ, unit=None):
        d = {"at": [round(v,2) for v in xy(s,t)], "type": typ}
        if unit is not None: d["unit"] = unit
        labels.append(d)
    # U1
    L(1.0,13.0,'living',1); L(0.2,18.5,'kitchen',1); L(2.45,18.5,'dining',1)
    L(5.0,12.0,'bedroom',1); L(5.0,17.5,'bathroom',1); L(9.3,12.5,'bedroom',1)
    L(8.8,15.4,'storeroom',1); L(7.25,17.0,'corridor',1)
    # U0
    L(12.0,12.5,'bedroom',0); L(14.45,12.5,'bathroom',0)
    L(17.6,13.0,'living',0); L(17.6,16.9,'kitchen',0); L(13.5,16.2,'corridor',0)
    # U2
    L(22.0,13.0,'living',2); L(22.0,16.8,'kitchen',2)
    L(24.9,11.8,'bathroom',2); L(24.9,15.8,'corridor',2); L(27.1,12.5,'bedroom',2)
    # U3
    L(31.5,12.0,'bedroom',3); L(29.3,12.5,'bathroom',3); L(29.0,15.5,'storeroom',3)
    L(31.2,15.2,'corridor',3); L(35.0,12.5,'living',3); L(35.0,15.8,'kitchen',3)
    # U5
    L(42.4,12.0,'bedroom',5); L(44.7,12.5,'bathroom',5); L(42.4,15.1,'corridor',5)
    L(38.8,12.5,'living',5); L(38.8,15.7,'kitchen',5)
    # U4
    L(46.8,12.5,'bedroom',4); L(47.1,15.5,'storeroom',4)
    L(50.4,12.5,'living',4); L(56.3,12.5,'dining',4); L(49.8,17.0,'kitchen',4)
    L(53.9,16.0,'corridor',4); L(53.9,19.2,'bathroom',4); L(56.3,18.0,'bedroom',4)
    # public
    L(15.0,18.6,'corridor')

    doors = []
    def D(s, t, w, kind):
        doors.append({"at":[round(v,2) for v in xy(s,t)], "width":w, "kind":kind})
    # stair -> corridor
    D(10.7,17.93,1.0,'room'); D(27.1,17.93,1.0,'room'); D(45.2,17.93,1.0,'room')
    # entrances
    D(7.25,19.14,1.0,'entrance'); D(13.0,cAB,1.0,'entrance'); D(24.6,cAB,1.0,'entrance')
    D(31.2,cBC,1.0,'entrance'); D(42.5,cBC,1.0,'entrance'); D(52.0,19.14,1.0,'entrance')
    # U1 rooms
    D(3.30,15.3,0.8,'room'); D(5.0,14.60,0.8,'room'); D(6.75,17.5,0.8,'room')
    D(7.75,12.5,0.8,'room'); D(8.9,14.62,0.7,'room')
    # U0 rooms
    D(12.8,14.64,0.8,'room'); D(14.45,14.64,0.8,'room'); D(15.30,15.3,0.8,'room')
    # U2 rooms
    D(23.90,14.5,0.8,'room'); D(24.9,13.60,0.8,'room'); D(25.88,14.15,0.8,'room')
    # U3 rooms
    D(30.14,14.24,0.8,'room'); D(31.5,13.80,0.8,'room'); D(32.30,15.0,0.8,'room')
    D(29.0,14.68,0.7,'room')
    # U5 rooms
    D(42.4,13.80,0.8,'room'); D(40.80,14.4,0.8,'room'); D(43.95,14.1,0.8,'room')
    # U4 rooms
    D(51.40,16.5,0.8,'room'); D(52.0,14.90,0.8,'room'); D(55.20,16.2,0.8,'room')
    D(53.9,17.60,0.8,'room'); D(48.20,12.5,0.8,'room'); D(47.1,14.65,0.7,'room')

    return walls, labels, doors

def simulate(P, verbose=True):
    walls_st, labels, doors = build(P)
    inner = OUTLINE.buffer(-FAC, join_style=2)
    core_union = unary_union(CORES)

    seg_index = []
    real_polys, hair_polys = [], []
    for pts, th in walls_st:
        line = LineString([xy(s,t) for s,t in pts])
        seg_index.append((pts, th, line))
        if th > 0:
            real_polys.append(line.buffer(th/2, cap_style=2, join_style=2))
        else:
            hair_polys.append(line.buffer(0.005, cap_style=2))
    wall_union = unary_union(real_polys + hair_polys)
    real_union = unary_union(real_polys)

    door_rects = []
    for d in doors:
        sx, sy = st(*d['at'])
        best = None
        for pts, th, line in seg_index:
            if th == 0: continue
            for i in range(len(pts)-1):
                ax, ay = pts[i]; bx, by = pts[i+1]
                dx, dy = bx-ax, by-ay
                L2 = dx*dx+dy*dy
                if L2 == 0: continue
                u = ((sx-ax)*dx+(sy-ay)*dy)/L2
                if -0.001 <= u <= 1.001:
                    px, py = ax+u*dx, ay+u*dy
                    dist = math.hypot(sx-px, sy-py)
                    if dist < 0.09:
                        ln = math.sqrt(L2)
                        ux, uy = dx/ln, dy/ln
                        w = d['width']/2
                        ext = th/2+0.03
                        corners = [(px-ux*w-uy*ext, py-uy*w+ux*ext),
                                   (px+ux*w-uy*ext, py+uy*w+ux*ext),
                                   (px+ux*w+uy*ext, py+uy*w-ux*ext),
                                   (px-ux*w+uy*ext, py-uy*w-ux*ext)]
                        door_rects.append(Polygon([xy(a,b) for a,b in corners]))
                        best = dist
                        break
            if best is not None: break
        if best is None:
            print("DOOR NOT ON WALL:", d)

    residual = inner.difference(unary_union([wall_union, core_union]))
    spaces = [g for g in residual.geoms if g.area > 0.02] if residual.geom_type=='MultiPolygon' else [residual]
    assigned = {}
    unit_areas = {}
    problems = []
    for lab in labels:
        pt = Point(lab['at'])
        hit = [i for i,sp in enumerate(spaces) if sp.contains(pt)]
        if len(hit) != 1:
            problems.append(f"label {lab} hits {len(hit)} spaces")
            continue
        i = hit[0]
        if i in assigned:
            problems.append(f"two labels in same space: {lab} and {assigned[i]}")
        assigned[i] = lab
        u = lab.get('unit')
        if u is not None:
            unit_areas[u] = unit_areas.get(u,0)+spaces[i].area
    unused = [sp for i,sp in enumerate(spaces) if i not in assigned]
    unused_area = sum(sp.area for sp in unused)
    coverage = 1 - unused_area/OUTLINE.area

    # connectivity: zero-thickness walls are open
    wall_cut = real_union.difference(unary_union(door_rects)) if door_rects else real_union
    res2 = inner.difference(unary_union([wall_cut, core_union]))
    comps = [g for g in res2.geoms if g.area > 0.05] if res2.geom_type=='MultiPolygon' else [res2]
    def comp_of(pt):
        return [i for i,cg in enumerate(comps) if cg.contains(pt)]
    pub = comp_of(Point(labels[-1]['at']))
    conn_ok = True
    if len(pub)!=1:
        conn_ok=False; problems.append(f"public corridor comps {pub}")
    else:
        pubcomp = pub[0]
        for u in range(6):
            ulabs = [lab for lab in labels if lab.get('unit')==u]
            cs = set()
            for lab in ulabs:
                cc = comp_of(Point(lab['at']))
                if len(cc)!=1:
                    conn_ok=False; problems.append(f"unit {u} {lab['type']} comps {cc}")
                cs.update(cc)
            if len(cs)!=1:
                conn_ok=False; problems.append(f"unit {u} not connected: {cs}")
            elif pubcomp not in cs:
                conn_ok=False; problems.append(f"unit {u} not connected to public corridor")

    targets = {0:64,1:97,2:47,3:47,4:97,5:47}
    if verbose:
        print("=== rooms ===")
        for i, lab in assigned.items():
            sp = spaces[i]
            cx, cy = st(*sp.centroid.coords[0])
            print(f"  u{lab.get('unit','-')} {lab['type']:9s} {sp.area:6.2f} m2  at st=({cx:.2f},{cy:.2f})")
        print("=== unit areas ===")
        for u in sorted(targets):
            a = unit_areas.get(u,0)
            print(f"unit {u}: {a:7.2f}  target {targets[u]}  dev {100*(a-targets[u])/targets[u]:+5.1f}%")
        print(f"coverage {100*coverage:.2f}%  unused {unused_area:.2f} m2")
        for sp in unused:
            if sp.area>0.25:
                cx,cy = st(*sp.centroid.coords[0])
                print(f"  unused {sp.area:6.2f} at st=({cx:.2f},{cy:.2f})")
        print("connectivity:", "OK" if conn_ok else "FAIL")
        for p in problems: print("  PROBLEM:", p)
    return unit_areas, coverage, conn_ok, problems

def emit(P, path='/home/agent/work/layout.json'):
    walls_st, labels, doors = build(P)
    clip = OUTLINE.buffer(-0.01, join_style=2)
    walls_out = []
    for pts, th in walls_st:
        line = LineString([xy(s,t) for s,t in pts])
        inter = line.intersection(clip)
        parts = []
        if inter.geom_type == 'LineString':
            parts = [inter]
        elif inter.geom_type == 'MultiLineString':
            parts = [g for g in inter.geoms if g.length > 0.02]
        for g in parts:
            walls_out.append({"path": [[round(x,2), round(y,2)] for x,y in g.coords],
                              "thickness": th})
    out = {"facade": FAC, "walls": walls_out, "labels": labels, "doors": doors}
    json.dump(out, open(path,'w'))
    return out

if __name__ == '__main__':
    simulate(P)
