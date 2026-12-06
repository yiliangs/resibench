import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, polygonize
from shapely.geometry import box

DATA = json.loads(open('/home/agent/work/input.json').read())
OUT = Polygon(DATA['outline'])
CORES = [Polygon(c['polygon']) for c in DATA['cores']]
FACADE = 0.45

Y0   = 11.2   # unit0 north boundary
X0E  = 8.85   # unit0 east boundary above shoulder
C3T  = 16.2   # public corridor north boundary west of cores
C2E  = 11.5   # east gallery east boundary
C2T  = 18.8   # east gallery north end / living south
YB   = 12.7   # unit1 south bedrooms north wall
HALLB= 14.1   # unit1 hall branch north face
BED2S= 19.0   # bed2 south / hall2 band north
B3N  = 17.94  # bath3 north / hall2 south

walls = []
def W(path, t):
    walls.append({"path": [[round(x,2),round(y,2)] for x,y in path], "thickness": t})

# ---- unit 0 ----
W([(0,Y0),(X0E,Y0)],0.25)
W([(X0E,9.1),(X0E,YB)],0.25)
W([(5.65,0),(5.65,3.05)],0.0)
W([(5.65,3.05),(8.0,3.05)],0.12)
W([(5.65,3.05),(5.65,5.0)],0.12)
W([(3.6,5.0),(8.0,5.0)],0.12)
W([(3.6,5.0),(3.6,Y0)],0.12)
W([(4.9,5.0),(4.9,Y0)],0.12)
W([(0,6.95),(3.6,6.95)],0.12)
W([(4.9,6.95),(8.0,6.95)],0.12)

# ---- public circulation / core walls ----
W([(6.29,13.42),(6.29,18.0)],0.26)     # cores west face (public face 6.16, core face 6.42)
W([(6.16,13.42),(8.2,13.42)],0.15)     # elevator south
W([(8.2,13.42),(8.2,14.82)],0.15)      # elevator east
W([(8.84,14.82),(8.84,C2T)],0.28)      # gallery west (seals core east slivers)
W([(C2E,YB),(C2E,C2T)],0.25)           # gallery east | unit1 hall
W([(8.7,C2T),(C2E,C2T)],0.25)          # gallery north | living
W([(0,C3T),(6.22,C3T)],0.25)           # corridor north (west block) | unit1
W([(6.3,18.02),(7.42,18.02)],0.12)     # stair north
W([(7.45,17.95),(8.84,17.95)],0.14)    # shaft north
W([(7.42,15.97),(8.84,15.97)],0.12)    # seal stair arm / shaft gap
W([(7.42,15.95),(7.42,18.02)],0.1)     # stair leg east hug

# ---- unit 1 east wing ----
LS = C2T + 0.05
W([(X0E,YB),(17.42,YB)],0.12)          # south bedrooms north
W([(12.0,9.1),(12.0,YB)],0.12)         # bed3 | bath2
W([(13.5,9.1),(13.5,YB)],0.12)         # bath2 | bed4
W([(12.6,HALLB),(12.6,LS)],0.12)       # hall east | kitchen
W([(12.6,HALLB),(17.42,HALLB)],0.12)   # hall branch north | kitchen/dining
W([(14.95,HALLB),(14.95,LS)],0.0)      # kitchen | dining open
W([(9.0,LS),(17.42,LS)],0.12)          # living south
W([(8.975,LS-0.06),(8.975,22.55)],0.0) # dining | living open

# ---- unit 1 north-west ----
W([(3.65,C3T),(3.65,22.5)],0.12)       # bed1 east
W([(3.65,B3N),(6.22,B3N)],0.12)        # bath3 north | hall2
W([(3.65,BED2S),(6.9,BED2S)],0.12)     # hall2 north | bed2
W([(6.9,B3N),(6.9,BED2S)],0.0)         # hall2 | dining open
W([(6.9,BED2S),(6.9,22.5)],0.12)       # bed2 east | dining
W([(7.8,22.55),(10.47,22.55)],0.15)    # balcony2 south

labels = [
 {"at":[2.5,2.5],"type":"living","unit":0},
 {"at":[6.7,1.7],"type":"kitchen","unit":0},
 {"at":[6.7,4.0],"type":"storeroom","unit":0},
 {"at":[4.25,8.5],"type":"corridor","unit":0},
 {"at":[6.3,6.0],"type":"bathroom","unit":0},
 {"at":[1.8,9.5],"type":"bedroom","unit":0},
 {"at":[6.5,9.5],"type":"bedroom","unit":0},
 {"at":[3.0,12.5],"type":"corridor"},
 {"at":[1.8,19.0],"type":"bedroom","unit":1},
 {"at":[4.9,20.5],"type":"bedroom","unit":1},
 {"at":[4.9,16.7],"type":"bathroom","unit":1},
 {"at":[4.9,18.3],"type":"corridor","unit":1},
 {"at":[7.5,19.8],"type":"dining","unit":1},
 {"at":[10.5,11.0],"type":"bedroom","unit":1},
 {"at":[12.7,11.0],"type":"bathroom","unit":1},
 {"at":[15.0,11.0],"type":"bedroom","unit":1},
 {"at":[12.0,16.0],"type":"corridor","unit":1},
 {"at":[13.7,16.5],"type":"kitchen","unit":1},
 {"at":[16.0,16.5],"type":"dining","unit":1},
 {"at":[13.5,20.2],"type":"living","unit":1},
 {"at":[9.2,23.2],"type":"balcony","unit":1},
]

doors = [
 {"at":[4.25,Y0],"width":1.0,"kind":"entrance"},
 {"at":[4.25,5.0],"width":0.85,"kind":"room"},
 {"at":[5.65,4.2],"width":0.8,"kind":"room"},
 {"at":[3.6,7.8],"width":0.85,"kind":"room"},
 {"at":[4.9,7.8],"width":0.85,"kind":"room"},
 {"at":[4.9,6.0],"width":0.8,"kind":"room"},
 {"at":[C2E,15.0],"width":1.0,"kind":"entrance"},
 {"at":[6.29,15.3],"width":0.9,"kind":"room"},
 {"at":[7.25,13.42],"width":0.9,"kind":"room"},
 {"at":[10.8,YB],"width":0.85,"kind":"room"},
 {"at":[12.7,YB],"width":0.8,"kind":"room"},
 {"at":[15.0,YB],"width":0.85,"kind":"room"},
 {"at":[13.5,HALLB],"width":0.85,"kind":"room"},
 {"at":[12.0,LS],"width":0.9,"kind":"room"},
 {"at":[14.5,LS],"width":1.2,"kind":"room"},
 {"at":[3.65,18.5],"width":0.85,"kind":"room"},
 {"at":[5.0,BED2S],"width":0.85,"kind":"room"},
 {"at":[4.5,B3N],"width":0.8,"kind":"room"},
 {"at":[9.5,22.55],"width":0.9,"kind":"room"},
]

def build():
    inner = OUT.buffer(-FACADE, join_style=2)
    wpolys = []
    zlines = []
    for w in walls:
        ls = LineString(w['path'])
        if w['thickness'] > 0:
            wpolys.append(ls.buffer(w['thickness']/2, cap_style=2, join_style=2))
        else:
            zlines.append(ls)
    wu = unary_union(wpolys)
    cu = unary_union(CORES)
    rem = inner.difference(wu).difference(cu)
    if zlines:
        sub = unary_union([rem.boundary] + zlines)
        faces = [p for p in polygonize(sub) if rem.contains(p.representative_point())]
    else:
        faces = list(rem.geoms) if isinstance(rem, MultiPolygon) else [rem]
    return inner, wu, cu, faces

def report(verbose=True):
    inner, wu, cu, faces = build()
    assigned = {}
    unit_area = {0:0.0,1:0.0}
    pub = 0.0
    balc = 0.0
    unused = []
    for f in faces:
        lab = None
        for L in labels:
            if f.contains(Point(L['at'])):
                lab = L; break
        if lab is None:
            unused.append(f)
        else:
            assigned[id(f)] = lab
            if lab['type']=='balcony':
                balc += f.area
            elif 'unit' in lab:
                unit_area[lab['unit']] += f.area
            else:
                pub += f.area
    used = sum(f.area for f in faces if id(f) in assigned)
    warea = wu.intersection(inner).area
    carea = cu.intersection(OUT).area
    fac = OUT.area - inner.area
    cov = (used + warea + carea + fac)/OUT.area
    print(f"plate {OUT.area:.2f} inner {inner.area:.2f}")
    print(f"unit0 net {unit_area[0]:.2f} (target 73)  unit1 net {unit_area[1]:.2f} (target 116)")
    print(f"public corridor {pub:.2f} balcony {balc:.2f} walls {warea:.2f} cores {carea:.2f} facade {fac:.2f}")
    print(f"coverage {cov*100:.2f}%  unused {sum(f.area for f in unused):.2f}")
    if verbose:
        for f in unused:
            if f.area > 0.05:
                print(f"  UNUSED {f.area:.2f} bounds {tuple(round(v,2) for v in f.bounds)}")
        for L in labels:
            for f in faces:
                if f.contains(Point(L['at'])):
                    print(f"  {L['type']:10s} u{L.get('unit','-')} {f.area:6.2f}  at {L['at']}")
                    break
            else:
                print(f"  !! LABEL NOT IN ANY FACE: {L}")
        for d in doors:
            p = Point(d['at'])
            ok = any(LineString(w['path']).distance(p) < 0.06 and w['thickness']>0 for w in walls)
            if not ok:
                print(f"  !! DOOR not on wall: {d}")
    return faces, assigned, dict(u0=unit_area[0],u1=unit_area[1],pub=pub,cov=cov,
                                 unused=sum(f.area for f in unused))

if __name__ == '__main__':
    report()
