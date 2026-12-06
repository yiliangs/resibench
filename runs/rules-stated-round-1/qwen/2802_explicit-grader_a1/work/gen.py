import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import transform

data = json.load(open('/home/agent/work/input.json'))
theta = 80.5989115022102
r = math.radians(90-theta); c,s = math.cos(r), math.sin(r)
OUT = Polygon(data['outline'])
def to_rot(poly): return transform(lambda x,y:(c*x-s*y, s*x+c*y), poly)
def to_orig_xy(xp,yp): return (c*xp + s*yp, -s*xp + c*yp)
O = to_rot(OUT)

FAC = 0.3
# rotated-frame constants
XL = 0.57      # main left facade outer
XR = 13.73     # main right facade outer
# internal column walls (absolute x')
W_LM = 5.0     # living | middle
W_H  = 7.8     # pocket | hall
W_MR = 9.3     # hall | right bedrooms
# staircase / corridor boundary wall centerlines (y')
S1b = 12.10    # unit0 top / corridorA bottom / stair1 bottom  (stair bottom 12.16)
S1t = 14.73    # corridorA top / unit1 bottom / stair1 top     (stair top 14.67)
S2b = 33.99    # unit2 top / corridorB bottom / stair2 bottom  (stair bottom 34.05)
S2t = 36.62    # corridorB top / unit3 bottom / stair2 top     (stair top 36.56)
MID = 24.35    # unit1 | unit2 boundary
T = 0.12       # internal wall thickness
TB = 0.15      # boundary/demising thickness

walls=[]; labels=[]; doors=[]
def W(path,t): walls.append({"path":[list(p) for p in path],"thickness":t})
def L(x,y,typ,unit=None):
    d={"at":[x,y],"type":typ}
    if unit is not None: d["unit"]=unit
    labels.append(d)
def D(x,y,w,kind): doors.append({"at":[x,y],"width":w,"kind":kind})

def outline_x_at(y):
    inter = O.intersection(LineString([(-5,y),(30,y)]))
    xs=[]
    gs=[inter] if inter.geom_type=='LineString' else list(inter.geoms)
    for g in gs: xs += [g.bounds[0],g.bounds[2]]
    return min(xs),max(xs)
def outline_y_at(x):
    inter = O.intersection(LineString([(x,-5),(x,60)]))
    ys=[]
    gs=[inter] if inter.geom_type=='LineString' else list(inter.geoms)
    for g in gs: ys += [g.bounds[1],g.bounds[3]]
    return min(ys),max(ys)

def hwall(y,x0,x1,t,ext_left=False,ext_right=False):
    if ext_left: x0 = outline_x_at(y)[0]
    if ext_right: x1 = outline_x_at(y)[1]
    W([(x0,y),(x1,y)],t)
def vwall(x,y0,y1,t,ext_bot=False,ext_top=False):
    if ext_bot: y0 = outline_y_at(x)[0]
    if ext_top: y1 = outline_y_at(x)[1]
    W([(x,y0),(x,y1)],t)

# ---- boundary / demising walls (full width) ----
hwall(S1b, None,None, TB, True,True)   # unit0 | corridorA+stair1
hwall(S1t, None,None, TB, True,True)   # corridorA+stair1 | unit1
hwall(S2b, None,None, TB, True,True)   # unit2 | corridorB+stair2
hwall(S2t, None,None, TB, True,True)   # corridorB+stair2 | unit3
hwall(MID, None,None, TB, True,True)   # unit1 | unit2

# ---- shaft enclosure rings (offset 0.05, t=0.1) ----
def ring(x0,y0,x1,y1): W([(x0,y0),(x1,y0),(x1,y1),(x0,y1),(x0,y0)],0.1)
# shaft2 in corridorA: core x5.16..7.47 y13.33..13.49
ring(5.11,13.28,7.52,13.54)
# shaft5 in corridorB: core x5.16..7.47 y35.21..35.38
ring(5.11,35.16,7.52,35.43)
# shaft3 unit0 bottom: core x5.74..7.52 y2.63..2.81
ring(5.69,2.58,7.57,2.86)
# shaft6 unit3 top: core x5.73..7.52 y45.91..46.08
ring(5.68,45.86,7.57,46.13)
# shafts 0,4 at MID boundary: core0 x5.73..7.49 y24.06..24.20 ; core4 y24.51..24.65
ring(5.68,24.01,7.54,MID)   # shaft0 ring top on boundary centerline
ring(5.68,MID,7.54,24.70)   # shaft4 ring bottom on boundary centerline

# ---- unit template ----
# local y measured from entrance end. flip=True means entrance at top (absolute y decreases inward)
def build_unit(idx, y_ent_wall, y_far, flip):
    # y_ent_wall: boundary wall centerline at entrance end; y_far: opposite boundary wall centerline (or None=facade)
    # interior faces
    ent_face = y_ent_wall + (TB/2 if not flip else -TB/2)  # room side
    # Actually entrance end wall: room is on inward side.
    # define local->absolute mapping
    if not flip:
        y0 = y_ent_wall + TB/2   # interior start (entrance end)
        y1 = (y_far - TB/2) if y_far is not None else None  # far end interior
        def Y(ly): return y0 + ly
        sgn = 1
    else:
        y0 = y_ent_wall - TB/2
        y1 = (y_far + TB/2) if y_far is not None else None
        def Y(ly): return y0 - ly
        sgn = -1
    # depth
    if y1 is None:
        # far end is facade: use outline at x=2
        dep = abs(outline_y_at(2.0)[0 if flip else 1] - y0)
    else:
        dep = abs(y1-y0)
    # vertical extents for walls (centerline to centerline / facade)
    va = y_ent_wall            # entrance-end boundary centerline
    vb = y_far if y_far is not None else (outline_y_at(W_LM)[0 if flip else 1])
    vtop = max(va,vb); vbot=min(va,vb)
    # column vertical walls (span entrance boundary to far boundary/facade)
    vwall(W_LM, vbot, vtop, T, ext_bot=(y_far is None and flip), ext_top=(y_far is None and not flip))
    vwall(W_MR, vbot, vtop, T, ext_bot=(y_far is None and flip), ext_top=(y_far is None and not flip))
    # hall/pocket wall x=W_H : open over dining band [0,2], wall elsewhere
    # dining band local y[0,2]
    # split x=W_H into open (dining) and wall
    d0,d1 = Y(0),Y(2.0)
    # open segment dining|hall
    W([(W_H,min(d0,d1)),(W_H,max(d0,d1))],0.0)
    # wall segments of x=W_H outside dining band
    lo,hi = sorted([vbot,vtop])
    a,b = sorted([d0,d1])
    if a>lo: W([(W_H,lo),(W_H,a)],T)
    if b<hi: W([(W_H,b),(W_H,hi)],T)
    # x=W_LM is a full wall (drawn above); living|dining connected by a door
    D(W_LM, Y(1.0), 0.9, "room")
    # dining|kitchen divider at local y=2 (x W_LM..W_H)
    hwall(Y(2.0), W_LM, W_H, T)
    # pocket splits (x W_LM..W_H): kitchen[2,4.5], bath1[4.5,6.9], bath2[6.9,8.7], storage[8.7,D]
    k0,k1 = 2.0,4.5
    b1,b2 = 4.5,6.9
    b3,b4 = 6.9,8.7
    s0 = 8.7
    for yy in [4.5,6.9,8.7]:
        hwall(Y(yy), W_LM, W_H, T)
    # right bedroom dividers at dep/3, 2dep/3 (x W_MR..right facade)
    hwall(Y(dep/3), W_MR, None, T, ext_right=True)
    hwall(Y(2*dep/3), W_MR, None, T, ext_right=True)
    # labels (local centroids -> absolute)
    def lab(lx,ly,typ):
        ax = lx; ay=Y(ly)
        L(round(ax,3),round(ay,3),typ,idx)
    lab(2.5, dep/2, "living")
    lab((W_LM+W_H)/2, 1.0, "dining")
    lab((W_H+W_MR)/2, dep/2, "corridor")  # hall (in-unit)
    lab((W_LM+W_H)/2, (k0+k1)/2, "kitchen")
    lab((W_LM+W_H)/2, (b1+b2)/2, "bathroom")
    lab((W_LM+W_H)/2, (b3+b4)/2, "bathroom")
    lab(W_LM+0.4, s0+0.3, "storeroom")
    lab((W_MR+XR)/2, dep/6, "bedroom")
    lab((W_MR+XR)/2, dep/2, "bedroom")
    lab((W_MR+XR)/2, 5*dep/6, "bedroom")
    # doors
    # entrance into hall at x'8.5 in entrance-end boundary wall
    D(8.5, y_ent_wall, 1.0, "entrance")
    # bedroom doors in x=W_MR wall
    for ly in [dep/6, dep/2, 5*dep/6]:
        D(W_MR, Y(ly), 0.85, "room")
    # kitchen / bath / storage doors in x=W_H wall
    D(W_H, Y((k0+k1)/2), 0.85, "room")
    D(W_H, Y((b1+b2)/2), 0.8, "room")
    D(W_H, Y((b3+b4)/2), 0.8, "room")
    D(W_H, Y((s0+dep)/2), 0.7, "room")

# unit0: entrance top wall S1b, far = facade (bottom). flip=True
build_unit(0, S1b, None, True)
# unit1: entrance bottom wall S1t, far = MID. flip=False
build_unit(1, S1t, MID, False)
# unit2: entrance top wall S2b, far = MID. flip=True
build_unit(2, S2b, MID, True)
# unit3: entrance bottom wall S2t, far = facade (top). flip=False
build_unit(3, S2t, None, False)

# corridor labels (public)
L(2.5,13.4,"corridor")
L(2.5,35.3,"corridor")

# ---- rotate back, round, emit ----
def rnd(v): return round(v+0.0,2)
out_walls=[]
for w in walls:
    pts=[]
    for xp,yp in w["path"]:
        x,y = to_orig_xy(xp,yp)
        pts.append([rnd(x),rnd(y)])
    out_walls.append({"path":pts,"thickness":w["thickness"]})
out_labels=[]
for l in labels:
    x,y = to_orig_xy(*l["at"])
    d={"at":[rnd(x),rnd(y)],"type":l["type"]}
    if "unit" in l: d["unit"]=l["unit"]
    out_labels.append(d)
out_doors=[]
for d in doors:
    x,y = to_orig_xy(*d["at"])
    out_doors.append({"at":[rnd(x),rnd(y)],"width":d["width"],"kind":d["kind"]})
res={"facade":FAC,"walls":out_walls,"labels":out_labels,"doors":out_doors}
json.dump(res, open('/home/agent/work/layout.json','w'), indent=1)
print('walls',len(out_walls),'labels',len(out_labels),'doors',len(out_doors))

# ---- quick centerline area estimate per unit (rotated) ----
# rebuild room rects approx for sanity
print('done')
