import json, math
import numpy as np
from shapely.geometry import Polygon, Point, LineString, MultiPolygon
from shapely.ops import unary_union, polygonize
from shapely import affinity

DATA = json.loads(open('/home/agent/work/prompt.md').read().split('```json')[1].split('```')[0])
OUTLINE = Polygon(DATA['outline'])
P0 = np.array([11.32, 1.7])
e1 = np.array([-11.07, 25.24]); e1 /= np.linalg.norm(e1)
e2 = np.array([e1[1], -e1[0]])

def to_xy(s, w):
    p = P0 + s*e1 + w*e2
    return [round(float(p[0]), 2), round(float(p[1]), 2)]

def sw_poly(pts):
    return Polygon([to_xy(s, w) for s, w in pts])

FACADE = 0.3
WALLS = []   # (list of (s,w), thickness)
LABELS = []  # (s, w, type, unit)
DOORS = []   # (s, w, width, kind, dir_s_or_w)  dir: 's' wall runs along s (door offset in w), 'w' wall runs along w

def wall(pts, t):
    WALLS.append((pts, t))

def label(s, w, typ, unit=None):
    LABELS.append((s, w, typ, unit))

def door(s, w, width, kind, along):
    # along='s' means wall is parallel to s-axis (constant w); door opening spans s
    DOORS.append((s, w, width, kind, along))

# ---------------- parameters ----------------
s0   = 4.0     # unit3 north / middle units south / corridor south
s1w  = 20.9    # unit0 north / unit1 west-part south
s1e  = 22.6    # unit2 north / corridor north / unit1 east-part south
wU0E = 7.005   # unit0 east wall centreline (face 7.08 flush with cores)
wCOR = 11.55   # corridor east wall / unit2 west wall centreline
tD   = 0.15    # demising
tP   = 0.12    # partition
tZ   = 0.0     # open plan

# core faces (s,w)
STAIR_W = 7.08; STAIR_E = 9.86; STAIR_S = 11.52; STAIR_N = 16.89
STAIR_BUMP_E = 10.16; BUMP_S = 13.23; BUMP_N = 14.95
E1_S=8.379; E1_N=9.723; E1_W=7.759; E1_E=9.178
E2_S=18.712; E2_N=19.97; E2_W=7.086; E2_E=9.845

# ---------------- demising / corridor walls ----------------
# unit0 east wall (full length)
wall([(s0, wU0E), (s1w, wU0E)], tD)
# corridor east wall / unit2 west wall
wall([(s0, wCOR), (s1e, wCOR)], tD)
# unit3 north wall: west part w<7.0 at s0 ; east part w>11.55 at s0 (straight full width)
wall([( -2.0, s0*0 + 0), ], 0) if False else None
# unit3 north boundary straight at s0 across full width (w -1.5 .. 17.5)
wall([(-1.5, 0)], 0) if False else None
wall([(s0, -1.5), (s0, 17.5)], tD)   # constant s=s0 wall (runs along w)
# unit1 south boundary: west part (w<7.0) at s1w ; east part (w>7.0) at s1e
wall([(s1w, -1.5), (s1w, 7.08)], tD)          # west part
wall([(s1e, 7.08), (s1e, 17.5)], tD)          # east part
# jog connecting at w=7.08 between s1w and s1e (unit1 west bulge east wall / corridor north ext west)
wall([(s1w, 7.005), (s1e, 7.005)], tD)
# corridor south end wall at s0 already part of unit3 north wall (w 7.08-11.55) -> entrance there
# corridor north end wall at s1e (w 7.08-11.55) part of unit1 east south wall -> entrance there

# core enclosure rings (wall just outside core, 0.15)
def ring_around(poly_sw, off=0.075):
    p = sw_poly(poly_sw)
    r = p.buffer(off, join_style=2)
    band = r.difference(p)
    return band
# stair ring
stair_sw = [(13.223,9.861),(11.521,9.858),(11.525,7.086),(16.889,7.080),(16.889,9.842),
            (15.009,9.848),(15.010,9.870),(14.947,9.864),(14.948,10.160),(13.233,10.161),
            (13.232,9.964),(13.223,9.960)]
# We'll add stair enclosure as explicit walls along faces (simpler, axis aligned approx)
wall([(STAIR_S, STAIR_W-0.075), (STAIR_N, STAIR_W-0.075)], tD)  # west (overlaps unit0 wall region) - skip duplicate
# Instead: stair south & north faces + east face segments
wall([(STAIR_S, STAIR_W), (STAIR_S, STAIR_E)], tD)             # south face
wall([(STAIR_N, STAIR_W), (STAIR_N, STAIR_E)], tD)             # north face
# east face lower (s 11.52-13.23) at w 9.935
wall([(STAIR_S, 9.935), (BUMP_S, 9.935)], tD)
# bump east at w 10.235 (s 13.23-14.95)
wall([(BUMP_S, 10.235), (BUMP_N, 10.235)], tD)
# east face upper (s 14.95-16.89)
wall([(BUMP_N, 9.935), (STAIR_N, 9.935)], tD)
# jogs connecting bump to lower/upper
wall([(BUMP_S, 9.935), (BUMP_S, 10.235)], tD)
wall([(BUMP_N, 9.935), (BUMP_N, 10.235)], tD)
# elevator1 ring (explicit)
wall([(E1_S, E1_W-0.075), (E1_S, E1_E+0.075)], tD)  # south
wall([(E1_N, E1_W-0.075), (E1_N, E1_E+0.075)], tD)  # north
wall([(E1_S, E1_E+0.075), (E1_N, E1_E+0.075)], tD)  # east
wall([(E1_S, E1_W-0.075), (E1_N, E1_W-0.075)], tD)  # west
# elevator2 ring
wall([(E2_S, E2_W-0.075), (E2_S, E2_E+0.075)], tD)
wall([(E2_N, E2_W-0.075), (E2_N, E2_E+0.075)], tD)
wall([(E2_S, E2_E+0.075), (E2_N, E2_E+0.075)], tD)
wall([(E2_S, E2_W-0.075), (E2_N, E2_W-0.075)], tD)

# ---------------- UNIT 0 (west middle, 4.5, 90) ----------------
# band w: west facade .. 6.93 ; hall east column w 5.83..6.93
h0 = 5.83
# living s 4.0-8.0 ; kitchen 8.0-10.4 (open) ; bath+storage 10.4-12.4 ; bed1 12.4-15.2 ; bed2 15.2-18.0 ; bed3 18.0-s1w
wall([(8.0, 1.0), (8.0, h0)], tZ)            # living/kitchen open
wall([(10.4, 1.0), (10.4, h0)], tP)          # kitchen/bath-storage
wall([(10.4, 3.4), (12.4, 3.4)], tP)         # bath | storage split (w=3.4)
wall([(12.4, 1.0), (12.4, h0)], tP)          # bath-storage / bed1
wall([(15.2, 1.0), (15.2, h0)], tP)          # bed1/bed2
wall([(18.0, 1.0), (18.0, h0)], tP)          # bed2/bed3
wall([(8.0, h0), (s1w, h0)], tP)             # hall west wall (from kitchen north to end)
# hall south boundary at s=8.0 (w h0..6.93) open to kitchen? kitchen east of w? kitchen spans w1.0-h0; hall east column.
# living/kitchen east boundary is hall wall starting s8.0; living (s4-8) east face w6.93 is unit0 east wall (corridor bulge south s4-8.38) -> living touches corridor bulge! need wall+door? living east at w6.93 s4-8 borders corridor bulge (s4-8.38). That's unit-corridor demising = unit0 east wall already there. Add door living->corridor? no, entrance via hall. living east wall is unit0 east wall (no door) fine.
# labels
label(6.0, 3.4, 'living', 0)
label(9.2, 3.0, 'kitchen', 0)
label(11.4, 2.2, 'bathroom', 0)
label(11.4, 4.6, 'storeroom', 0)
label(13.8, 3.4, 'bedroom', 0)
label(16.6, 3.4, 'bedroom', 0)
label(19.4, 3.4, 'bedroom', 0)
label(14.0, 6.4, 'corridor', 0)   # hall
# doors unit0
door(10.6, wU0E, 1.0, 'entrance', 's')   # entrance east wall into hall (hall s8-20.9 covers 10.6)
door(9.0, h0, 0.85, 'room', 's')         # hall->kitchen (kitchen s8-10.4) at w=h0 wall runs along s
door(11.4, h0, 0.8, 'room', 's')         # hall->bath? bath w1-3.4 not adjacent hall(w5.83). storage w3.4-5.83 adjacent hall. fix below
door(13.8, h0, 0.85, 'room', 's')        # hall->bed1
door(16.6, h0, 0.85, 'room', 's')        # hall->bed2
door(19.4, h0, 0.85, 'room', 's')        # hall->bed3
door(8.0, 6.3, 0.9, 'room', 'w')         # hall->living? living s4-8 east column w5.83-6.93 is hall(s8+). living north wall s8 w h0-6.93 -> door hall(s8+) to living(s<8) at s=8 w6.3
# bath door: bath w1-3.4 s10.4-12.4 ; accessed from storage? make bath door from hall via storage not allowed. Instead bath east wall w3.4 adjacent storage; give bath door to kitchen at s10.4 w2.2
door(10.4, 2.2, 0.8, 'room', 'w')         # kitchen->bath
door(10.4, 4.6, 0.8, 'room', 'w')         # kitchen->storage

# ---------------- UNIT 2 (east middle, 3.5, 74) ----------------
p2 = 14.6   # passage east boundary (passage w 14.6..15.73? no passage west of rooms) 
# rooms west column w 11.625..14.6 ; passage east w 14.6..15.73 (1.13)
# living s4-9.5 full width ; kitchen 9.5-12.0 w11.625-14.6 ; hall 9.5-12 w14.6-15.73 ; passage 12-19.6 w14.6-15.73
# bed1 12-15.6 w11.625-14.6 ; bed2 15.6-19.6 w11.625-14.6 ; bath 19.6-21.6 w11.625-13.8 ; storage 19.6-21.6 w13.8-14.6 ; end 21.6-s1e
wall([(9.5, 11.625), (9.5, 17.0)], tZ)     # living/kitchen+hall open (full width) -> but hall should be separate; use tP for hall part
# redo: living north wall s9.5 full width partition except open kitchen
WALLS.pop()
wall([(9.5, 11.625), (9.5, p2)], tZ)       # living/kitchen open
wall([(9.5, p2), (9.5, 17.0)], tP)         # living/hall
wall([(12.0, 11.625), (12.0, p2)], tP)     # kitchen/bed1
wall([(12.0, p2), (12.0, 17.0)], tP)       # hall/passage continue (no wall needed passage same space) -> remove
WALLS.pop()
wall([(15.6, 11.625), (15.6, p2)], tP)     # bed1/bed2
wall([(19.6, 11.625), (19.6, p2)], tP)     # bed2/bath-storage
wall([(19.6, 13.8), (21.6, 13.8)], tP)     # bath|storage
wall([(21.6, 11.625), (21.6, 17.0)], tP)   # bath-storage / end room
wall([(12.0, p2), (19.6, p2)], tP)         # passage west wall (bed1/bed2 east)
# end room 21.6-s1e full width -> assign to bed2? make it storeroom2 or extend hall. label as corridor(unit2) extension
label(6.7, 13.6, 'living', 2)
label(10.7, 13.0, 'kitchen', 2)
label(10.7, 15.2, 'corridor', 2)
label(13.8, 13.0, 'bedroom', 2)
label(17.6, 13.0, 'bedroom', 2)
label(20.6, 12.6, 'bathroom', 2)
label(20.6, 14.2, 'storeroom', 2)
label(22.1, 13.6, 'corridor', 2)
label(16.0, 15.2, 'corridor', 2)  # passage (same unit corridor space, may merge with hall)
door(6.0, wCOR, 1.0, 'entrance', 's')      # entrance west wall into living
door(10.7, p2, 0.85, 'room', 's')          # hall->kitchen? kitchen w11.6-14.6 adjacent passage wall w14.6 s9.5-12 hall. door hall->kitchen at w=p2 s10.7
door(13.8, p2, 0.85, 'room', 's')          # passage->bed1
door(17.6, p2, 0.85, 'room', 's')          # passage->bed2
door(20.6, p2, 0.8, 'room', 's')           # passage->storage (w13.8-14.6 adj passage) 
door(19.6, 12.6, 0.8, 'room', 'w')         # bed2->bath? bath s19.6-21.6 w11.6-13.8; door from passage end? passage ends 19.6. bath north of bed2. door bed2->bath at s19.6 w12.6
door(21.6, 15.2, 0.85, 'room', 'w')        # passage/end->end room

# ---------------- UNIT 3 (south, 3.5, 75) ----------------
# full width s < s0. Split: west living, east beds etc. Use w split at 7.0 and 11.55 naturally.
# living west s -1.5..4 w -1..7 ; kitchen mid ; beds east
# Simple: living (w -0.7..6.93, s -1.2..4) big; kitchen (w 6.93..11.55 south part); bed east
# Let's do: wall w=7.0 from s -1.5..s0 ; wall w=11.55 s -1.5..s0
wall([(-1.5, 7.0), (s0, 7.0)], tP)
wall([(-1.5, 11.55), (s0, 11.55)], tP)
# west zone living s -1.2..4 w -0.7..7 (≈5.2*7.7=40 too big) split living/bed
wall([(1.0, -1.5), (1.0, 7.0)], tP)   # west zone split s=1.0: south living? 
# south part s<1.0 west = living ; north part 1.0..4 west = bedroom
# mid zone w7..11.55: kitchen s -1.2..1.5 ; hall 1.5..4
wall([(1.5, 7.0), (1.5, 11.55)], tP)
# east zone w11.55..17: bed2 s -1.2..1.8 ; bath+storage 1.8..4
wall([(1.8, 11.55), (1.8, 17.5)], tP)
wall([(1.8, 14.3), (4.0, 14.3)], tP)
label(-0.2, 3.0, 'living', 3)
label(2.5, 3.0, 'bedroom', 3)
label(0.2, 9.3, 'kitchen', 3)
label(2.8, 9.3, 'corridor', 3)
label(0.2, 14.0, 'bedroom', 3)
label(2.9, 12.9, 'bathroom', 3)
label(2.9, 15.6, 'storeroom', 3)
door(2.8, 10.5, 1.0, 'entrance', 'w')   # entrance from corridor south end (s0 wall) at w10.5 into hall
door(1.0, 3.0, 0.9, 'room', 'w')        # living->bedroom west (s=1.0 wall)
door(1.5, 9.3, 0.85, 'room', 'w')       # kitchen->hall
door(0.2, 7.0, 0.9, 'room', 's')        # living->kitchen (w7 wall)
door(2.8, 7.0, 0.85, 'room', 's')       # hall->bedroom west (w7 wall s1-4)
door(2.8, 11.55, 0.85, 'room', 's')     # hall->bath? bath w11.55-14.3 s1.8-4 adj hall(w7-11.55) at w11.55 -> door
door(0.2, 11.55, 0.9, 'room', 's')      # kitchen->bed2 east (w11.55 s<1.8)
door(1.8, 12.9, 0.8, 'room', 'w')       # bed2->bath
door(1.8, 15.6, 0.8, 'room', 'w')       # bed2->storage

# ---------------- UNIT 1 (north, 4.5, 89) ----------------
# west part w<7.0 s>s1w ; east part w>7.0 s>s1e
# west: living s s1w..27.7 w -0.7..7 -> split
wall([(24.3, -1.5), (24.3, 7.0)], tP)   # west split: south living(s1w-24.3) north bedroom(24.3-27.7)
# east part: w7..17 s>s1e. hall near entrance (w10.5 s s1e). 
wall([(s1e, 7.0), (s1e, 17.5)], tD) if False else None  # already unit1 east south wall
# east rooms: bed2 w7..11 s s1e..24.5 ; bed3 w11..17 s s1e..24.5 ; living/kitchen north
wall([(24.5, 7.0), (24.5, 17.5)], tP)
wall([(s1e, 11.0), (24.5, 11.0)], tP)
# north band s24.5..27.7 w7..17: living w7..12.5 ; kitchen w12.5..17
wall([(24.5, 12.5), (28.0, 12.5)], tP)
# bath/storage in west part north? west bedroom 24.3-27.7 w-0.7..7 (3.4*7.7=26 big) split bath
wall([(24.3, 3.5), (28.0, 3.5)], tP)  # west north: bedroom w-0.7..3.5 ; bath+storage w3.5..7
wall([(26.0, 3.5), (26.0, 7.0)], tP)
label(22.5, 3.0, 'living', 1)
label(25.8, 1.5, 'bedroom', 1)
label(25.2, 5.2, 'bathroom', 1)
label(26.9, 5.2, 'storeroom', 1)
label(23.5, 9.0, 'bedroom', 1)
label(23.5, 14.0, 'bedroom', 1)
label(26.0, 9.5, 'living', 1) if False else None
label(26.0, 9.5, 'dining', 1)
label(26.0, 14.5, 'kitchen', 1)
# hall unit1: need entrance at s1e w10.5 -> into bed2 zone? entrance should open to hall. add hall strip
# revise: entrance opens to a hall at east part south. Make bed2 start s s1e+1.5 with hall s s1e..s1e+1.5 w7..11
wall([(s1e+1.5, 7.0), (s1e+1.5, 11.0)], tP)
label(s1e+0.7, 9.0, 'corridor', 1)
door(s1e, 10.5, 1.0, 'entrance', 'w')    # entrance corridor north end into hall
door(s1e+1.5, 9.0, 0.85, 'room', 'w')    # hall->bed2
door(23.5, 11.0, 0.85, 'room', 's')      # bed2->bed3? need hall access. 
door(24.5, 9.0, 0.9, 'room', 'w')        # bed2->dining
door(24.5, 14.0, 0.9, 'room', 'w')       # bed3->kitchen? 
door(26.0, 12.5, 0.9, 'room', 's')       # dining->kitchen
door(24.3, 1.5, 0.9, 'room', 'w')        # living west->bedroom west
door(24.3, 5.2, 0.8, 'room', 'w')        # living west->bath
door(26.0, 5.2, 0.8, 'room', 'w')        # bedroom west->storage? 
door(22.5, 7.0, 0.9, 'room', 's')        # living west->bed2 (w7 wall)

# ---------------- public corridor labels & doors ----------------
label(12.0, 10.7, 'corridor')      # spine
label(6.0, 8.5, 'corridor')        # south bulge
label(17.8, 8.5, 'corridor')       # bulge stair/elev2
label(21.5, 9.0, 'corridor')       # north ext
door(14.1, 10.235, 1.1, 'room', 's')   # stair door (bump)
door(9.05, E1_E+0.075, 0.9, 'room', 's')  # elev1 landing
door(19.3, E2_E+0.075, 0.9, 'room', 's')  # elev2 landing

# ================= build & simulate =================
def build():
    walls_xy = [{'path': [to_xy(s, w) for s, w in pts], 'thickness': t} for pts, t in WALLS if len(pts) >= 2]
    labels_xy = [{'at': to_xy(s, w), 'type': typ, **({'unit': u} if u is not None else {})} for s, w, typ, u in LABELS]
    doors_xy = [{'at': to_xy(s, w), 'width': wd, 'kind': k} for s, w, wd, k, a in DOORS]
    return {'facade': FACADE, 'walls': walls_xy, 'labels': labels_xy, 'doors': doors_xy}

def simulate(layout):
    interior = OUTLINE.buffer(-FACADE, join_style=2)
    bands = []
    for wll in layout['walls']:
        t = wll['thickness']
        ls = LineString(wll['path'])
        if t > 0:
            bands.append(ls.buffer(t/2, cap_style=2, join_style=2))
        else:
            bands.append(ls.buffer(0.002, cap_style=2))
    cores = [Polygon(c['polygon']) for c in DATA['cores']]
    free = interior.difference(unary_union(bands)).difference(unary_union(cores))
    comps = list(free.geoms) if hasattr(free, 'geoms') else [free]
    comps = [c for c in comps if c.area > 0.05]
    # assign labels
    res = []
    for lab in layout['labels']:
        pt = Point(lab['at'])
        found = None
        for c in comps:
            if c.contains(pt):
                found = c; break
        res.append((lab, found.area if found else None, found))
    return comps, res

if __name__ == '__main__':
    layout = build()
    comps, res = simulate(layout)
    print('num components', len(comps))
    tot = {}
    for lab, area, c in res:
        u = lab.get('unit', 'public')
        print(f"{str(u):>6} {lab['type']:<10} at {lab['at']} area={area if area is None else round(area,2)}")
        if area is not None and u != 'public':
            tot[u] = tot.get(u, 0) + area
    print('--- unit totals ---')
    for u, a in sorted(tot.items()):
        tgt = DATA['programme'][u]['net_area']
        print(f'unit {u}: {a:.2f}  target {tgt}  diff {a-tgt:+.2f}')
    unl = [c for c in comps if not any(lab['at'] and c.contains(Point(lab['at'])) for lab in layout['labels'])]
    print('unlabeled comps areas:', [round(c.area,2) for c in unl])
    json.dump(layout, open('/home/agent/work/layout.json', 'w'))
