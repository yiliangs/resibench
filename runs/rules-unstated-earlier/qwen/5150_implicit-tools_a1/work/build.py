import json, math
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import polygonize, unary_union

data = json.loads(open('/home/agent/work/prompt.md').read().split('```json')[1].split('```')[0])
TH = math.atan2(14.71-13.67, 16.55-15.09)
C, S = math.cos(TH), math.sin(TH)

def to_xy(p):
    u, v = p
    return (round(u*C - v*S, 2), round(u*S + v*C, 2))

def core_poly(poly):
    if isinstance(poly, dict):
        return Polygon(poly['exterior'], poly['holes'])
    return Polygon(poly)

outline = Polygon(data['outline'])
cores = [core_poly(c['polygon']) for c in data['cores']]
FAC = 0.4

walls, labels, doors = [], [], []
def W(path, t): walls.append((path, t))
def L(at, typ, unit=None): labels.append((at, typ, unit))
def D(at, w, kind, direction): doors.append((at, w, kind, direction))

# ================= public corridor =================
# north strip v 6.0..7.55 ; west strip u 17.2..18.49 v -2.1..5.925 ; south strip v -2.1..-0.825 u 17.2..23.4
W([(11.5, 6.0), (17.2, 6.0)], 0.15)       # corridor south (unit2 north), west of west-strip
W([(18.59, 6.0), (23.45, 5.955)], 0.15)   # stair north wall (follows tilt)
W([(11.45, 7.4), (25.3, 7.4)], 0.2)        # corridor north / unit1 south
W([(17.2, -2.1), (17.2, 6.0)], 0.1)       # west strip west wall (unit2 east)
W([(18.585, -0.75), (18.585, 6.0)], 0.2)  # stair west wall
W([(23.44, -2.1), (23.44, 4.0)], 0.15)
W([(23.44, 5.85), (23.44, 6.0)], 0.15)    # stair east wall
W([(18.59, -0.64), (23.45, -0.72)], 0.1)  # stair south wall (follows tilt)
W([(17.2, -2.1), (23.45, -2.1)], 0.15)    # south strip south wall
W([(19.95, -8.2), (19.95, -2.1)], 0.2)    # unit2 / unit0 demising below stair

W([(20.16, 3.86), (23.32, 3.82)], 0.16)   # fill stair flight slot

# ================= UNIT 2 (west wing) =================
W([(14.55, 0.0), (14.55, 5.925)], 0.1)    # living | hall/kitchen
W([(14.55, 3.35), (17.2, 3.35)], 0.1)     # hall | kitchen
W([(14.55, 0.0), (14.55, 3.35)], 0.0)     # living | kitchen open
W([(11.45, 0.0), (13.2, 0.0)], 0.0)        # living | dining open
W([(13.2, 0.0), (17.2, 0.0)], 0.1)        # dining/living | passage/bath
W([(13.2, -3.55), (13.2, 0.0)], 0.1)      # dining | passage
W([(14.55, -2.35), (14.55, 0.0)], 0.1)    # passage | bath
W([(14.55, -2.1), (19.85, -2.1)], 0.15)   # bath south / passage ext north
W([(11.45, -3.55), (19.85, -3.55)], 0.1)   # passage | bedrooms
W([(14.35, -8.0), (14.35, -3.55)], 0.15)  # bed1 | bed2
W([(11.44, 1.2), (12.7, 1.2), (12.7, 2.6), (11.44, 2.6)], 0.1)  # shaft1 closet

# ================= UNIT 1 (north wing) =================
W([(11.5, 11.975), (18.55, 11.975)], 0.1) # beds south / spine north
W([(14.95, 11.975), (14.95, 16.05)], 0.15) # bed1 | bed2
W([(18.55, 10.8), (18.55, 16.05)], 0.15)   # bed2 east / living west
W([(18.55, 11.0), (21.9, 11.0)], 0.1)     # living south
W([(21.9, 11.0), (25.3, 11.0)], 0.0)      # living | kitchen open
W([(12.9, 10.8), (15.6, 10.8)], 0.1)      # spine south (west of leg)
W([(16.8, 10.8), (18.55, 10.8)], 0.1)     # spine south (east of leg)
W([(12.9, 10.8), (12.9, 11.975)], 0.1)    # spine west
W([(15.6, 7.5), (15.6, 10.8)], 0.1)      # bed3 east / hall leg west
W([(16.8, 7.5), (16.8, 10.9)], 0.1)      # hall leg east / bath west
W([(19.5, 7.5), (19.5, 11.0)], 0.1)      # bath | store
W([(16.8, 10.9), (21.9, 10.9)], 0.1)      # bath/store north
W([(21.9, 7.5), (21.9, 11.0)], 0.1)      # store | kitchen

# ================= UNIT 0 (east + below stair) =================
W([(21.5, -4.3), (21.5, -2.175)], 0.15)   # store east / spine west
W([(20.05, -4.3), (31.45, -4.3)], 0.15)  # spine south / beds north
W([(21.5, -2.1), (31.45, -2.1)], 0.15)     # spine north (bath2 south / living south)
W([(23.45, -8.2), (23.45, -4.25)], 0.15)  # bed2 | bed3
W([(26.95, -8.2), (26.95, -4.25)], 0.15)  # bed3 | bed4
W([(31.45, -8.2), (31.45, -3.4)], 0.15)   # bed4 | bed1
W([(31.45, -4.3), (31.45, -1.0)], 0.15)   # spine east / bath1 west
W([(31.45, -3.45), (35.75, -3.45)], 0.15)   # bed1 north / bath1 south
W([(33.5, -3.45), (33.5, -1.0)], 0.0)     # bath1 | walk-in open
W([(31.45, -1.0), (35.75, -1.0)], 0.15)     # bath1 north / living south
W([(28.45, -2.1), (28.45, 0.5)], 0.15)     # bath2 east / living west
W([(28.45, 0.5), (28.45, 3.9)], 0.0)      # kitchen | living open
W([(23.45, 0.5), (28.45, 0.5)], 0.15)      # bath2/WC north / kitchen+pantry south
W([(25.2, -2.1), (25.2, 0.5)], 0.15)       # WC | bath2
W([(25.2, 0.5), (25.2, 3.9)], 0.15)        # pantry | kitchen
W([(28.45, -2.1), (28.45, -2.46), (29.06, -2.46), (29.06, -2.1)], 0.1)  # shaft2 box
# loggia NE corner
W([(30.45, 0.0), (30.45, 3.9)], 0.15)
W([(30.45, -0.05), (35.75, -0.05)], 0.15)

# ================= labels =================
L((14.0, 6.8), 'corridor')
# unit 2
L((12.9, 3.0), 'living', 2)
L((12.2, -1.8), 'dining', 2)
L((15.9, 1.7), 'kitchen', 2)
L((15.9, 4.7), 'corridor', 2)
L((13.8, -1.8), 'corridor', 2)
L((15.9, -1.0), 'bathroom', 2)
L((12.8, -6.0), 'bedroom', 2)
L((17.0, -6.0), 'bedroom', 2)
L((12.0, 1.9), 'storeroom', 2)
# unit 1
L((21.8, 13.5), 'living', 1)
L((23.5, 9.2), 'kitchen', 1)
L((13.1, 14.0), 'bedroom', 1)
L((16.7, 14.0), 'bedroom', 1)
L((13.0, 9.2), 'bedroom', 1)
L((15.9, 11.4), 'corridor', 1)
L((18.2, 9.2), 'bathroom', 1)
L((20.7, 9.2), 'storeroom', 1)
# unit 0
L((32.0, -0.3), 'living', 0)
L((26.8, 2.2), 'kitchen', 0)
L((26.0, -2.9), 'corridor', 0)
L((21.7, -6.0), 'bedroom', 0)
L((25.2, -6.0), 'bedroom', 0)
L((28.9, -6.0), 'bedroom', 0)
L((33.2, -6.0), 'bedroom', 0)
L((32.5, -2.4), 'bathroom', 0)
L((34.5, -2.4), 'storeroom', 0)
L((26.8, -0.7), 'bathroom', 0)
L((24.3, -0.7), 'bathroom', 0)
L((20.8, -2.9), 'storeroom', 0)
L((24.3, 2.2), 'storeroom', 0)
L((33.0, 2.3), 'balcony', 0)

# ================= doors =================
D((21.0, 5.98), 1.0, 'room', (1, 0))        # corridor <-> stair landing
D((16.2, 7.4), 1.0, 'entrance', (1, 0))    # unit1
D((15.8, 6.0), 1.0, 'entrance', (1, 0))    # unit2
D((22.5, -2.1), 1.0, 'entrance', (1, 0))   # unit0
# unit2
D((14.55, 4.6), 0.8, 'room', (0, 1))       # living <-> hall
D((15.8, 3.35), 0.8, 'room', (1, 0))       # hall <-> kitchen
D((13.9, 0.0), 0.8, 'room', (1, 0))        # living <-> passage
D((14.55, -1.2), 0.8, 'room', (0, 1))      # passage <-> bath
D((13.8, -3.55), 0.8, 'room', (1, 0))      # passage <-> bed1
D((16.0, -3.55), 0.8, 'room', (1, 0))      # passage <-> bed2
D((13.2, -1.8), 0.8, 'room', (0, 1))       # dining <-> passage
D((12.7, 1.9), 0.7, 'room', (0, 1))        # living <-> closet
# unit1
D((13.5, 11.975), 0.8, 'room', (1, 0))
D((16.7, 11.975), 0.8, 'room', (1, 0))
D((13.5, 10.8), 0.8, 'room', (1, 0))
D((18.55, 11.5), 0.9, 'room', (0, 1))
D((16.8, 9.2), 0.8, 'room', (0, 1))
D((21.9, 9.2), 0.8, 'room', (0, 1))
# unit0
D((22.4, -4.3), 0.8, 'room', (1, 0))
D((25.2, -4.3), 0.8, 'room', (1, 0))
D((28.9, -4.3), 0.8, 'room', (1, 0))
D((32.7, -3.45), 0.8, 'room', (1, 0))
D((26.8, -2.1), 0.8, 'room', (1, 0))
D((24.3, -2.1), 0.8, 'room', (1, 0))
D((29.5, -2.1), 0.9, 'room', (1, 0))
D((21.5, -2.9), 0.7, 'room', (0, 1))
D((30.45, 2.2), 0.9, 'room', (0, 1))       # living <-> loggia
D((31.45, -3.9), 0.8, 'room', (0, 1))
D((25.2, 2.2), 0.8, 'room', (0, 1))        # pantry <-> kitchen

# ================= converter =================
def bands_and_lines(wall_list):
    bands, lines = [], []
    for path, t in wall_list:
        pts = [to_xy(p) for p in path]
        if t > 0 and t != 0.16 and pts[0] != pts[-1]:
            # extend open ends 0.06 to seal T-junctions against rounding
            for end in (0, -1):
                a, b2 = (pts[0], pts[1]) if end == 0 else (pts[-1], pts[-2])
                dx, dy = a[0]-b2[0], a[1]-b2[1]
                n = math.hypot(dx, dy)
                pts[end] = (round(a[0]+dx/n*0.06, 2), round(a[1]+dy/n*0.06, 2))
        ls = LineString(pts)
        if t <= 0:
            lines.append(ls)
        else:
            bands.append(ls.buffer(t/2, cap_style=2, join_style=2))
    return bands, lines

def door_poly(at, w, direction, depth=0.5):
    ax, ay = to_xy(at)
    dx, dy = direction[0]*C - direction[1]*S, direction[0]*S + direction[1]*C
    n = math.hypot(dx, dy); dx, dy = dx/n, dy/n
    nx, ny = -dy, dx
    p1 = (ax - dx*w/2, ay - dy*w/2); p2 = (ax + dx*w/2, ay + dy*w/2)
    return Polygon([(p1[0]-nx*depth/2, p1[1]-ny*depth/2),
                    (p2[0]-nx*depth/2, p2[1]-ny*depth/2),
                    (p2[0]+nx*depth/2, p2[1]+ny*depth/2),
                    (p1[0]+nx*depth/2, p1[1]+ny*depth/2)])

def faces(open_doors):
    bands, lines = bands_and_lines(walls)
    if open_doors:
        lines = []
        dps = [door_poly(at, w, d) for at, w, k, d in doors]
        bands = [b.difference(unary_union(dps)) for b in bands]
    inner = outline.buffer(-FAC, join_style=2)
    edges = [inner.boundary] + [b.boundary for b in bands if not b.is_empty] + \
            [c.boundary for c in cores] + lines
    fs = list(polygonize(unary_union(edges)))
    solid = unary_union([b for b in bands if not b.is_empty] + cores)
    stair_ext = Polygon(data['cores'][2]['polygon']['exterior'])
    out = []
    for f in fs:
        if f.area < 0.05: continue
        if not inner.contains(f.representative_point()): continue
        if solid.contains(f.representative_point()): continue
        if stair_ext.contains(f.representative_point()): continue
        out.append(f)
    return out

closed = faces(False)
opened = faces(True)

def find(fs, at):
    p = Point(to_xy(at))
    hit = [f for f in fs if f.contains(p)]
    return max(hit, key=lambda f: f.area) if hit else None

def uv(p):
    return (round(p.x*C + p.y*S, 2), round(-p.x*S + p.y*C, 2))

print('--- closed faces:', len(closed))
labelled = {}
for at, typ, unit in labels:
    f = find(closed, at)
    if f is None:
        print('!! label in no face', at, typ, unit); continue
    if id(f) in labelled:
        print('!! two labels in one face', at, typ, unit, 'with', labelled[id(f)])
    labelled[id(f)] = (typ, unit, at)
nets = {}
for f in closed:
    if id(f) in labelled:
        typ, unit, at = labelled[id(f)]
        print(f'{str(unit):>4} {typ:<10} {f.area:7.2f}  at {at}')
        if unit is not None and typ != 'balcony':
            nets[unit] = nets.get(unit, 0) + f.area
    else:
        print(f'  -- UNLABELLED {f.area:7.2f} near uv {uv(f.representative_point())}')
        if f.area > 0.5:
            print('     bounds uv:', uv(Point(f.bounds[0], f.bounds[1])), uv(Point(f.bounds[2], f.bounds[3])))
print('NETS', {k: round(v, 1) for k, v in sorted(nets.items())}, 'targets {0:127, 1:104, 2:87}')

print('--- open faces:', len(opened))
f = find(opened, (14.0, 6.8))
share = [(t, u) for a2, t, u in labels if find(opened, a2) is not None and f.equals(find(opened, a2))]
print('public corridor component area', round(f.area, 1))
print('connected:', share)
