import json, math
import numpy as np
from shapely.geometry import Polygon, box, LineString, Point
from shapely import affinity
from shapely.ops import unary_union, polygonize, split

data = json.load(open('input.json'))
fr = json.load(open('frame.json'))
ang, OX, OY = fr['ang'], fr['OX'], fr['OY']
outline = Polygon(data['outline'])
def to_frame(g):
    g = affinity.rotate(g, math.degrees(-ang), origin=(0,0))
    return affinity.translate(g, -OX, -OY)
def from_frame(g):
    g = affinity.translate(g, OX, OY)
    return affinity.rotate(g, math.degrees(ang), origin=(0,0))
of = to_frame(outline)
cores = [to_frame(Polygon(c['polygon'])) for c in data['cores']]
FAC = 0.3
interior = of.difference(of.boundary.buffer(FAC))

# stair bands (x0,x1,ytop)
SB = [(c.bounds[0], c.bounds[2], c.bounds[3]) for c in cores]
LAND_D = 1.3
# unit positions: (x_a, x_b, stair_index, side, unit_index, rooms, target, slice_delta)
# side = which outer wall faces the stair: 'R' means stair at right (x_b), 'L' stair at left (x_a)
POS = [
    (0.0,   SB[0][0], 0, 'R', 0, 3.5, 73, 1.4),
    (SB[0][1], 18.45, 0, 'L', 1, 2.5, 61, 0.0),
    (18.45, SB[1][0], 1, 'R', 2, 3.5, 73, 0.6),
    (SB[1][1], 38.06, 1, 'L', 3, 3.5, 72, 1.1),
    (38.06, SB[2][0], 2, 'R', 4, 2.5, 62, 0.0),
    (SB[2][1], of.bounds[2], 2, 'L', 5, 2.5, 63, 0.0),
]
YTOP = of.bounds[3]
walls = []   # (path, thickness) in frame
labels = []  # (x,y,type,unit)
doors = []   # (x,y,width,kind)
def W(path, t): walls.append((path, t))
def L(x,y,t,u=None): labels.append((x,y,t,u))
def D(x,y,w,k): doors.append((x,y,w,k))

# per stair: horizontals spanning flanking units + band, and above-landing verticals
for si,(sx0,sx1,syt) in enumerate(SB):
    lt = syt + LAND_D
    left_units = [p for p in POS if p[2]==si and p[3]=='R']
    right_units = [p for p in POS if p[2]==si and p[3]=='L']
    xa = left_units[0][0]; xb = right_units[0][1]
    W([(xa,syt),(xb,syt)], 0.2)     # hall-south / landing-core wall
    W([(xa,lt),(xb,lt)], 0.2)       # hall-north / landing-top wall
    # stair side verticals below landing top
    W([(sx0,0.0),(sx0,lt)], 0.2)
    W([(sx1,0.0),(sx1,lt)], 0.2)
    # above-landing verticals (slice aware)
    dl = left_units[0][7]; dr = right_units[0][7]
    lax = sx0 + dl; rax = sx1 - dr
    W([(lax,lt),(lax,YTOP)], 0.2)
    W([(rax,lt),(rax,YTOP)], 0.2)
    # landing label + door to stair
    L((sx0+sx1)/2, (syt+lt)/2, 'corridor', None)
    D((sx0+sx1)/2, syt, 1.0, 'room')

# unit-unit demising verticals (mid splits)
for x in (18.45, 38.06):
    W([(x,0.0),(x,YTOP)], 0.2)

for (a,b,si,side,ui,rooms,target,dl) in POS:
    sx0,sx1,syt = SB[si]; lt = syt + LAND_D
    w = b-a
    # north zone stair-side boundary extends by slice
    if side=='R': nb = sx0 + dl if dl else b
    else: nb = a
    na = a if side=='R' else (sx1 - dl if dl else a)
    # actually north zone spans [na2, nb2]:
    if side=='R':
        na2, nb2 = a, (sx0+dl if dl else b)
    else:
        na2, nb2 = (sx1-dl if dl else a), b
    hmid = (syt+lt)/2
    # entrance door on stair-side wall
    ex = b if side=='R' else a
    D(ex, hmid, 1.0, 'entrance')
    if rooms==3.5:
        xn = na2 + {0:5.0, 2:4.46, 3:4.6}[ui]
        W([(xn,lt),(xn,YTOP)], 0.1)
        L((na2+xn)/2, lt+1.2, 'living', ui)
        L((xn+nb2)/2, lt+1.2, 'bedroom', ui)
        D((na2+xn)/2, lt, 0.85, 'room')
        D((xn+nb2)/2, lt, 0.85, 'room')
        xs1 = a+0.36*w; xs2 = a+0.74*w
        W([(xs1,0.0),(xs1,syt)], 0.1)
        W([(xs2,0.0),(xs2,syt)], 0.1)
        L((a+xs1)/2, syt-1.2, 'kitchen', ui)
        L((xs1+xs2)/2, syt-1.2, 'bedroom', ui)
        W([(xs2,syt-2.3),(b,syt-2.3)], 0.1)
        L((xs2+b)/2, syt-1.0, 'bathroom', ui)
        L((xs2+b)/2, syt-3.1, 'storeroom', ui)
        D((a+xs1)/2, syt, 0.85, 'room')
        D((xs1+xs2)/2, syt, 0.85, 'room')
        D((xs2+b)/2, syt, 0.85, 'room')
        D(xs2, syt-3.1, 0.8, 'room')
    else:
        L((na2+nb2)/2, lt+1.2, 'living', ui)
        D((na2+nb2)/2, lt, 0.85, 'room')
        xs1 = a+0.30*w; xs2 = a+0.70*w
        W([(xs1,0.0),(xs1,syt)], 0.1)
        W([(xs2,0.0),(xs2,syt)], 0.1)
        L((a+xs1)/2, syt-1.2, 'kitchen', ui)
        L((xs1+xs2)/2, syt-1.2, 'bedroom', ui)
        W([(xs2,syt-2.3),(b,syt-2.3)], 0.1)
        L((xs2+b)/2, syt-1.0, 'bathroom', ui)
        L((xs2+b)/2, syt-3.1, 'storeroom', ui)
        D((a+xs1)/2, syt, 0.85, 'room')
        D((xs1+xs2)/2, syt, 0.85, 'room')
        D((xs2+b)/2, syt, 0.85, 'room')
        D(xs2, syt-3.1, 0.8, 'room')
    L((a+b)/2, hmid, 'corridor', ui)

# ---- convert to original coords, round 2dp
def pt(p):
    q = from_frame(Point(p)).coords[0]
    return [round(q[0],2), round(q[1],2)]
clipped = []
for path,t in walls:
    inter = LineString(path).intersection(of.buffer(-0.01))
    segs = list(inter.geoms) if inter.geom_type=='MultiLineString' else ([inter] if inter.geom_type=='LineString' else [])
    for g in segs:
        if g.length > 0.05:
            clipped.append((list(g.coords), t))
walls = clipped
out = {'facade': FAC,
       'walls': [{'path':[pt(p) for p in path], 'thickness':t} for path,t in walls],
       'labels': [{'at':pt((x,y)), 'type':t, **({'unit':u} if u is not None else {})} for x,y,t,u in labels],
       'doors': [{'at':pt((x,y)), 'width':w, 'kind':k} for x,y,w,k in doors]}
json.dump(out, open('layout.json','w'), indent=1)

# ---- checker: replicate converter in FRAME using unrounded geometry for diagnosis
solid = interior.difference(unary_union([LineString(p).buffer(t/2, cap_style=2) for p,t in walls if t>0]))
solid = solid.difference(unary_union(cores))
zero = [LineString(p) for p,t in walls if t==0]
faces = list(polygonize(unary_union([solid.boundary]+zero)))
faces = [f for f in faces if f.area>0.5]
print('num faces', len(faces))
tot = {}
for x,y,t,u in labels:
    hit = [f for f in faces if f.contains(Point(x,y))]
    if not hit:
        print('LABEL MISS', x,y,t,u); continue
    f = hit[0]
    if u is not None: tot[u] = tot.get(u,0)+f.area
    print(f'label {t:9s} u={u} area={f.area:6.2f}')
for p in POS:
    ui=p[4]; print('unit',ui,'target',p[6],'net',round(tot.get(ui,0),2),'err',round(tot.get(ui,0)-p[6],2))
print('unused area', round(solid.area - sum(f.area for f in faces),2))
