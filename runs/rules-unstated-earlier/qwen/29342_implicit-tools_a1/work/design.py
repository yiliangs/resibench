import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize
from shapely import affinity

O = (0.0, 10.15)
u = (0.8369, -0.5473)
v = (0.5473, 0.8369)

def S(s, t):
    return (round(O[0] + s*u[0] + t*v[0], 2), round(O[1] + s*u[1] + t*v[1], 2))

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
core_ext = data['cores'][0]['polygon']['exterior']
core_holes = data['cores'][0]['polygon']['holes']
core = Polygon(core_ext, core_holes)

F = 0.38          # facade
TW = 0.15         # internal wall
TD = 0.20         # demising / core-adjacent
SD = 9.2          # demising line below core (s)
CL = 5.6          # corridor left
CR = 11.6         # corridor right
CB = 4.6          # corridor bottom (t)
CT = 6.47         # corridor top (t)

walls_st = []  # (list of (s,t), thickness)
def W(pts, th):
    walls_st.append((pts, th))

# --- core / corridor envelope ---
W([(6.78, CT), (6.78, 11.40)], TD)          # core left (outside core face)
W([(9.26, CT), (9.26, 11.40)], TD)          # core right (outside core face)
W([(CL, CT), (6.78, CT)], TD)               # corridor top left
W([(9.26, CT), (CR, CT)], TD)               # corridor top right
W([(CL, CB), (CL, CT)], TD)                 # corridor left
W([(CR, CB), (CR, CT)], TD)                 # corridor right (unit0 entrance)
W([(CL, CB), (CR, CB)], TD)                 # corridor bottom (unit1 entrance)
W([(SD, 0.0), (SD, CB)], TD)                # demising below core

# --- unit 1 (left, 4.5 rooms) ---
W([(0.0, 9.04), (6.78, 9.04)], TW)          # U1 top bedrooms sill
W([(3.61, 9.04), (3.61, 12.84)], TW)        # U2 bed3/bed2
W([(3.36, CB), (3.36, 8.30)], TW)           # U3 bed1 right
W([(2.50, 8.30), (3.36, 8.30)], TW)         # U4 stub bottom
W([(2.50, 8.30), (2.50, 9.04)], TW)         # U5 stub left
W([(4.56, CT), (4.56, 9.04)], TW)           # U6 hallvert/bath
W([(4.56, 6.53), (6.78, 6.53)], TW)         # U7 bath bottom
W([(3.36, 0.0), (3.36, CB)], TW)            # U8 living right
W([(3.36, 3.40), (SD, 3.40)], TW)           # U9 hallB bottom
W([(6.46, 0.0), (6.46, 3.40)], TW)          # U10 kitchen/storeroom
W([(0.0, CB), (CL, CB)], TW)                # U11 internal frontage

# --- unit 0 (right, 5.5 rooms) ---
W([(9.26, 9.04), (18.60, 9.04)], TW)        # V1 top bedrooms sill
W([(12.36, 9.04), (12.36, 12.84)], TW)      # V2a bedA/bedB
W([(15.46, 9.04), (15.46, 12.84)], TW)      # V2b bedB/bedC
W([(11.36, CT), (11.36, 9.04)], TW)         # bath/hallC
W([(13.46, CT), (13.46, 9.04)], TW)         # hallC/bedD
W([(17.21, CT), (17.21, 9.04)], TW)         # bedD/stub
W([(17.21, 2.60), (17.21, CT)], TW)         # living/hallE2
W([(17.21, 0.0), (17.21, 2.60)], TW)        # unused pocket left
W([(17.21, 2.60), (18.60, 2.60)], TW)       # unused pocket top
W([(13.66, 0.0), (13.66, 4.94)], TW)        # hallE/living
W([(13.66, 4.94), (17.21, 4.94)], TW)       # living top
W([(13.46, CT), (17.21, CT)], TW)           # hall strip/bedD
W([(8.80, 3.06), (13.66, 3.06)], TW)        # kitchen top
W([(11.56, 3.06), (11.56, CB)], TW)         # storeroom/hallE
W([(10.26, 3.06), (10.26, CB)], TW)         # WC/storeroom

# zero-thickness open-plan divider: none for now

labels_st = [
    # unit 1
    ((1.8, 2.4), 'living', 1),
    ((4.9, 1.9), 'kitchen', 1),
    ((7.6, 1.9), 'storeroom', 1),
    ((6.0, 4.0), 'corridor', 1),
    ((1.6, 6.5), 'bedroom', 1),
    ((3.96, 7.0), 'corridor', 1),
    ((5.7, 7.8), 'bathroom', 1),
    ((1.9, 10.8), 'bedroom', 1),
    ((5.2, 10.8), 'bedroom', 1),
    # unit 0
    ((10.8, 10.8), 'bedroom', 0),
    ((13.9, 10.8), 'bedroom', 0),
    ((16.9, 10.8), 'bedroom', 0),
    ((15.3, 7.8), 'bedroom', 0),
    ((10.3, 7.8), 'bathroom', 0),
    ((12.6, 5.5), 'corridor', 0),
    ((17.7, 5.0), 'corridor', 0),
    ((15.4, 2.5), 'living', 0),
    ((10.2, 1.7), 'kitchen', 0),
    ((9.6, 3.8), 'bathroom', 0),
    ((10.9, 3.8), 'storeroom', 0),
    # public
    ((8.6, 5.5), 'corridor', None),
]

doors_st = [
    ((6.2, CB), 0.95, 'entrance'),    # unit1 entrance
    ((CR, 5.5), 0.95, 'entrance'),    # unit0 entrance
    ((3.96, CB), 0.8, 'room'),        # hallvert-hallB
    ((3.36, 4.0), 0.8, 'room'),       # living-hallB
    ((4.9, 3.40), 0.8, 'room'),       # kitchen-hallB
    ((7.5, 3.40), 0.8, 'room'),       # storeroom-hallB
    ((3.36, 6.5), 0.8, 'room'),       # bed1-hallvert
    ((4.56, 7.6), 0.8, 'room'),       # bath-hallvert
    ((2.95, 9.04), 0.8, 'room'),      # bed3-stub
    ((4.0, 9.04), 0.8, 'room'),       # bed2-hallvert
    ((11.85, 9.04), 0.8, 'room'),     # bedA-hallC
    ((12.9, 9.04), 0.8, 'room'),      # bedB-hallC
    ((17.7, 9.04), 0.8, 'room'),      # bedC-stub
    ((17.21, 7.6), 0.8, 'room'),      # bedD-stub
    ((11.36, 7.6), 0.8, 'room'),      # bath-hallC
    ((12.6, 3.06), 0.8, 'room'),      # hallE-kitchen? (kitchen top door to hallE)
    ((9.6, 3.06), 0.7, 'room'),       # WC-kitchen
    ((10.9, 3.06), 0.7, 'room'),      # storeroom-kitchen
    ((15.3, 4.94), 0.9, 'room'),      # living-hall strip
    ((17.21, 5.7), 0.8, 'room'),      # hall strip-hallE2
]

def build():
    facade_band = outline.difference(outline.buffer(-F))
    inner = outline.buffer(-F).difference(core)
    wall_polys = []
    zero_lines = []
    for pts, th in walls_st:
        xy = [S(s, t) for s, t in pts]
        if th == 0:
            zero_lines.append(LineString(xy))
        else:
            wall_polys.append(LineString(xy).buffer(th/2, cap_style=2, join_style=2))
    wu = unary_union(wall_polys)
    doors = []
    for (s, t), w, kind in doors_st:
        p = S(s, t)
        doors.append((p, w, kind, (s, t)))
    # door openings: remove from wall union along wall direction
    openings = []
    for (s, t), w, kind in doors_st:
        # find wall containing point, get direction
        best = None
        for pts, th in walls_st:
            if th == 0: continue
            ls = LineString([S(a, b) for a, b in pts])
            if ls.distance(Point(S(s, t))) < th/2 + 0.02:
                # direction at nearest segment
                d = ls.interpolate(ls.project(Point(S(s, t))))
                # segment direction
                coords = list(ls.coords)
                pr = ls.project(Point(S(s, t)))
                acc = 0
                dirv = (1, 0)
                for i in range(len(coords)-1):
                    seg = LineString([coords[i], coords[i+1]])
                    if acc + seg.length >= pr - 1e-9:
                        dx = coords[i+1][0]-coords[i][0]; dy = coords[i+1][1]-coords[i][1]
                        L = math.hypot(dx, dy); dirv = (dx/L, dy/L); break
                    acc += seg.length
                best = (th, dirv)
                break
        if best is None:
            print('DOOR NOT ON WALL', s, t); continue
        th, dirv = best
        p = S(s, t)
        n = (-dirv[1], dirv[0])
        hw = w/2
        ht = th/2 + 0.03
        rect = Polygon([
            (p[0]-dirv[0]*hw-n[0]*ht, p[1]-dirv[1]*hw-n[1]*ht),
            (p[0]+dirv[0]*hw-n[0]*ht, p[1]+dirv[1]*hw-n[1]*ht),
            (p[0]+dirv[0]*hw+n[0]*ht, p[1]+dirv[1]*hw+n[1]*ht),
            (p[0]-dirv[0]*hw+n[0]*ht, p[1]-dirv[1]*hw+n[1]*ht),
        ])
        openings.append(rect)
    return inner, wu, openings, zero_lines

def rooms(inner, wu, openings, zero_lines, open_doors):
    solid = wu
    if open_doors:
        solid = wu.difference(unary_union(openings))
    region = inner.difference(solid)
    if zero_lines:
        # split by zero-thickness lines
        parts = [region]
        for zl in zero_lines:
            new = []
            for p in parts:
                new.extend([g for g in p.difference(zl.buffer(0.001)).geoms] if p.difference(zl.buffer(0.001)).geom_type=='MultiPolygon' else [p.difference(zl.buffer(0.001))])
            parts = new
        polys = [g for p in parts for g in (p.geoms if p.geom_type=='MultiPolygon' else [p])]
    else:
        polys = list(region.geoms) if region.geom_type == 'MultiPolygon' else [region]
    return [p for p in polys if p.area > 0.05]

inner, wu, openings, zl = build()
closed = rooms(inner, wu, openings, zl, False)
opened = rooms(inner, wu, openings, zl, True)

print('inner area', inner.area)
print('closed rooms', len(closed), 'opened rooms', len(opened))
labinfo = []
for (s, t), typ, unit in labels_st:
    p = Point(S(s, t))
    hit = [r for r in closed if r.contains(p)]
    if not hit:
        print('LABEL MISSES', s, t, typ, unit)
        labinfo.append((typ, unit, 0))
    else:
        labinfo.append((typ, unit, hit[0].area))
tot = {}
for typ, unit, a in labinfo:
    print(f'{str(unit):>4} {typ:10} {a:6.2f}')
    if unit is not None:
        tot[unit] = tot.get(unit, 0) + a
print('unit totals', tot)
unl = [r.area for r in closed if not any(r.contains(Point(S(s,t))) for (s,t),_,_ in labels_st)]
print('unlabeled areas', [round(a,2) for a in unl])

# connectivity: every labeled room must reach public corridor via doors
pub = [r for r in opened if any(r.contains(Point(S(s,t))) and unit is None for (s,t),_,unit in labels_st)]
print('public components', len(pub))
if pub:
    pubu = unary_union(pub)
    for (s, t), typ, unit in labels_st:
        if unit is None: continue
        p = Point(S(s, t))
        hit = [r for r in opened if r.contains(p)]
        if not hit:
            print('OPEN LABEL MISSES', s, t); continue
        ok = hit[0].touches(pubu) or hit[0].intersects(pubu) or any(hit[0].distance(g) < 0.02 for g in (pubu.geoms if pubu.geom_type=='MultiPolygon' else [pubu]))
        if not ok:
            print('NOT CONNECTED', typ, unit, s, t)

# export
# extra checks: wall-core overlap, door extent within wall segment
for pts, th in walls_st:
    if th == 0: continue
    wp = LineString([S(a, b) for a, b in pts]).buffer(th/2, cap_style=2, join_style=2)
    ov = wp.intersection(core).area
    if ov > 0.02:
        print('WALL OVERLAPS CORE', pts, round(ov, 3))
for (s, t), w, kind in doors_st:
    p = Point(S(s, t))
    for pts, th in walls_st:
        if th == 0: continue
        ls = LineString([S(a, b) for a, b in pts])
        if ls.distance(p) < th/2 + 0.02:
            pr = ls.project(p)
            if pr - w/2 < -0.01 or pr + w/2 > ls.length + 0.01:
                print('DOOR OVERFLOWS WALL', s, t, round(pr,2), round(ls.length,2))
            break
out = {
    'facade': F,
    'walls': [{'path': [S(s, t) for s, t in pts], 'thickness': th} for pts, th in walls_st],
    'labels': [{'at': S(s, t), 'type': typ, **({'unit': unit} if unit is not None else {})} for (s, t), typ, unit in labels_st],
    'doors': [{'at': S(s, t), 'width': w, 'kind': kind} for (s, t), w, kind in doors_st],
}
json.dump(out, open('/home/agent/work/layout.json', 'w'))
print('wrote layout.json')
