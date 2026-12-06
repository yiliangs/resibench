import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize
from shapely import affinity
import numpy as np

inp = json.load(open('/home/agent/work/input.json'))
ANG = math.radians(56.78)
C, S = math.cos(ANG), math.sin(ANG)
U0, V0 = 8.69, -13.05   # local U = u - U0 along 56.78deg, V = v - V0

def to_world(p):
    u, v = p[0] + U0, p[1] + V0
    return (u*C - v*S, u*S + v*C)

def to_local(p):
    x, y = p
    return (x*C + y*S - U0, -x*S + y*C - V0)

outline = Polygon([to_local(p) for p in inp['outline']])
corep = inp['cores'][0]['polygon']
core = Polygon([to_local(p) for p in corep['exterior']],
               [[to_local(p) for p in h] for h in corep['holes']])

FACADE = 0.25

# ---------------- design (local coords) ----------------
# wall helper
def W(path, t):
    return {"path": path, "thickness": t}

walls_local = [
    W([[3.95,0.05],[3.95,14.75]], 0.20),          # A  west column spine
    W([[0.02,10.00],[3.95,10.00]], 0.20),         # h4 unit0/unit1 bump
    W([[3.95,7.96],[12.60,7.96]], 0.20),          # h3 unit0 / corridor
    W([[3.95,11.83],[12.60,11.83]], 0.22),        # h5 corridor+core / unit1
    W([[0.02,3.65],[3.95,3.65]], 0.10),           # h1 bedroomA/kitchen
    W([[0.02,5.95],[3.95,5.95]], 0.10),           # h2 kitchen/bedroomB
    W([[7.40,0.05],[7.40,7.96]], 0.10),           # F living | hall spine
    W([[8.90,0.05],[8.90,7.96]], 0.10),           # G hall spine | east col
    W([[7.40,2.10],[8.90,2.10]], 0.10),           # h9 bath2 | hall
    W([[8.90,3.30],[12.60,3.30]], 0.10),          # h10 bedC | bath1
    W([[8.90,4.80],[12.60,4.80]], 0.10),          # h11 bath1 | bedD
    W([[5.65,11.83],[5.65,13.45]], 0.10),         # B hall | bath1 (u1)
    W([[9.55,11.83],[9.55,13.45]], 0.10),         # C bath1 | kitchen (u1)
    W([[0.02,13.35],[3.95,13.35]], 0.10),         # h6 bed1 | bath2 (u1)
    W([[5.65,13.45],[12.60,13.45]], 0.10),        # h7 bath1,kitchen | hall leg
    W([[0.02,14.75],[12.60,14.75]], 0.10),        # h8 service | north band
    W([[5.35,14.75],[5.35,18.63]], 0.10),         # D living | bed2
    W([[8.95,14.75],[8.95,18.63]], 0.10),         # E bed2 | bed3
]

labels_local = [
    (2.00,1.90,'bedroom',0),
    (2.00,4.80,'kitchen',0),
    (2.00,8.00,'bedroom',0),
    (5.70,4.00,'living',0),
    (8.15,1.10,'bathroom',0),
    (8.15,5.00,'corridor',0),
    (10.60,1.70,'bedroom',0),
    (10.60,4.05,'bathroom',0),
    (10.60,6.40,'bedroom',0),
    (2.00,11.50,'bedroom',1),
    (2.00,14.00,'bathroom',1),
    (4.80,13.00,'corridor',1),
    (7.50,12.60,'bathroom',1),
    (11.00,12.60,'kitchen',1),
    (2.80,16.60,'living',1),
    (7.10,16.60,'bedroom',1),
    (10.70,16.60,'bedroom',1),
    (5.10,10.00,'corridor',None),
]

doors_local = [
    (8.15,7.96,1.00,'entrance'),
    (7.40,5.50,0.90,'room'),
    (3.95,2.00,0.90,'room'),
    (3.95,4.80,0.90,'room'),
    (3.95,7.00,0.90,'room'),
    (8.90,2.70,0.90,'room'),
    (8.90,4.05,0.90,'room'),
    (8.90,6.40,0.90,'room'),
    (8.15,2.10,0.90,'room'),
    (5.00,11.83,1.00,'entrance'),
    (4.80,14.75,0.90,'room'),
    (3.95,12.60,0.90,'room'),
    (7.00,14.75,0.90,'room'),
    (10.70,14.75,0.90,'room'),
    (5.65,12.60,0.90,'room'),
    (11.00,13.45,0.90,'room'),
    (2.00,14.75,0.90,'room'),
]

# ---------------- build / analyse ----------------
def wall_poly(w):
    ls = LineString(w['path'])
    if w['thickness'] == 0:
        return ls.buffer(0.0001, cap_style=2, join_style=2)
    return ls.buffer(w['thickness']/2.0, cap_style=2, join_style=2)

def analyse(verbose=True):
    facade_band = outline.difference(outline.buffer(-FACADE))
    wpolys = [wall_poly(w) for w in walls_local]
    wu = unary_union(wpolys)
    occupied = unary_union([facade_band, wu, core])
    free = outline.difference(occupied)
    parts = [g for g in (free.geoms if hasattr(free,'geoms') else [free]) if g.area > 1e-9]
    # assign labels
    lab_polys = []
    for (u,v,t,un) in labels_local:
        p = Point(u,v)
        hit = [g for g in parts if g.contains(p)]
        lab_polys.append((t,un,hit[0] if hit else None, p))
    if verbose:
        print('free parts:', len(parts))
        tot_net = {0:0.0, 1:0.0}
        claimed = 0.0
        for g in parts:
            ls = [ (t,un) for (t,un,h,p) in lab_polys if h is not None and h.equals(g)]
            if ls:
                t,un = ls[0]
                claimed += g.area
                if un is not None: tot_net[un] += g.area
                print(f'  {t:9s} u={un} area={g.area:7.2f} bounds={tuple(round(x,2) for x in g.bounds)}')
            else:
                print(f'  UNLABELED area={g.area:7.3f} bounds={tuple(round(x,2) for x in g.bounds)}')
        print('net unit0 %.2f (target 92, lim 82.8-101.2)' % tot_net[0])
        print('net unit1 %.2f (target 78, lim 70.2-85.8)' % tot_net[1])
        cov = (claimed + occupied.intersection(outline).area) / outline.area
        print('coverage approx %.4f' % cov)
        print('outline area %.2f' % outline.area)
    return parts, lab_polys

def emit():
    out = {"facade": FACADE,
           "walls": [{"path": [[round(x,2) for x in to_world(p)] for p in w['path']],
                      "thickness": w['thickness']} for w in walls_local],
           "labels": [{"at": [round(x,2) for x in to_world((u,v))], "type": t,
                       **({"unit": un} if un is not None else {})} for (u,v,t,un) in labels_local],
           "doors": [{"at": [round(x,2) for x in to_world((u,v))], "width": wd, "kind": k}
                     for (u,v,wd,k) in doors_local]}
    json.dump(out, open('/home/agent/work/layout.json','w'))
    return out

if __name__ == '__main__':
    analyse()
    emit()
    print('wrote layout.json')
