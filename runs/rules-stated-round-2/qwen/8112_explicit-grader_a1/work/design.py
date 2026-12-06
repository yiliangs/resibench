import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
from shapely import affinity

OUTLINE = [[1.73,10.64],[1.87,10.82],[3.65,13.21],[5.32,12.21],[9.42,17.69],[9.98,18.45],[8.53,19.79],[10.43,22.32],[10.58,22.52],[12.14,24.6],[12.48,25.07],[12.9,24.82],[14.1,24.1],[14.74,24.95],[18.83,30.42],[18.82,30.42],[17.34,31.69],[19.13,34.08],[19.2,34.18],[20.97,36.54],[22.62,35.55],[22.86,35.87],[31.7,29.26],[31.71,29.27],[31.97,29.08],[29.5,25.78],[29.25,5.97+20.0],[29.24,25.97],[29.14,26.05],[28.79,26.32],[26.25,22.92],[24.79,20.97],[20.83,15.68],[20.43,15.13],[16.01,9.21],[15.02,7.89],[14.58,7.3],[12.01,3.87],[12.73,3.34],[12.59,3.16],[12.6,3.14],[10.45,0.26],[10.44,0.26],[10.25,0.0],[3.64,4.95],[1.48,6.56],[1.47,6.55],[1.22,6.73],[1.42,7.0],[0.96,7.43],[0.0,8.32]]
OUTLINE[25] = [29.5,25.78]
OUTLINE[26] = [29.25,25.97]
CORES = [
 [[11.09,11.76],[15.21,8.68],[13.87,6.89],[9.75,9.97]],
 [[25.08,21.89],[20.93,24.99],[22.3,26.82],[26.45,23.71]],
]
FACADE = 0.2

def uv2xy(u, v):
    return (round(10.25 + 0.6*u + 0.8*v, 2), round(0.8*u - 0.6*v, 2))

def xy2uv(x, y):
    return (0.6*x + 0.8*y - 6.15, 0.8*x - 0.6*y - 8.2)

# walls in uv: (path, thickness)
W = []
def wall(pts, t):
    W.append((pts, t))

# spine walls
wall([[0.05,-7.75],[36.25,-7.75]], 0.1)          # upper corridor / BL,BR top
wall([[9.92,-6.43],[26.4,-6.43]], 0.1)       # lower corridor (BM top)
wall([[7.68,-1.0],[7.68,-7.75]], 0.15)      # BL | stair1 / corridor end
wall([[9.92,-1.0],[9.92,-6.43]], 0.15)      # BM | stair1
wall([[26.4,-1.0],[26.4,-6.43]], 0.15)      # BM | stair2
wall([[28.69,-1.0],[28.69,-7.75]], 0.15)    # BR | stair2 / corridor end

# BL (unit 2)
wall([[4.25,-1.05],[4.25,-3.35]], 0.0)        # kitchen open to living
wall([[2.5,-0.1],[2.5,-3.35]], 0.1)        # storeroom | kitchen
wall([[0.1,-3.35],[4.25,-3.35]], 0.1)        # kitchen/storeroom | bedroom
wall([[3.95,-3.35],[3.95,-7.75]], 0.1)       # bedroom | living/bath
wall([[3.95,-5.85],[7.68,-5.85]], 0.1)       # living | bath

# BR (unit 4) mirror u' = 36.37 - u
wall([[32.12,-1.05],[32.12,-3.35]], 0.0)
wall([[33.72,-0.1],[33.72,-3.35]], 0.1)
wall([[32.12,-3.35],[36.2,-3.35]], 0.1)
wall([[32.42,-3.35],[32.42,-7.75]], 0.1)
wall([[28.69,-5.85],[32.42,-5.85]], 0.1)

# BM (unit 0)
wall([[9.92,-2.77],[26.4,-2.77]], 0.1)       # balcony wall
wall([[12.25,-2.77],[12.25,-6.43]], 0.0)     # kitchen open to living
wall([[17.45,-2.77],[17.45,-6.43]], 0.1)     # living | hall
wall([[19.65,-2.77],[19.65,-6.43]], 0.1)
wall([[17.45,-4.92],[19.65,-4.92]], 0.1)     # hall | bedroom
wall([[24.45,-2.77],[24.45,-6.43]], 0.1)     # bedroom | bath

# U0 (unit 1)
wall([[3.25,-7.75],[3.25,-13.15]], 0.1)       # bedroom | living
wall([[6.7,-7.75],[6.7,-9.05]], 0.1)         # living | hall
wall([[6.7,-9.05],[6.7,-11.2]], 0.0)        # living open to kitchen
wall([[6.7,-9.05],[10.9,-9.05]], 0.1)        # hall | kitchen/bath
wall([[8.75,-9.05],[8.75,-11.2]], 0.1)      # kitchen | bath
wall([[10.9,-7.75],[10.9,-11.2]], 0.15)      # U0 | U1

# U1 (unit 3)
wall([[14.75,-7.75],[14.75,-9.05]], 0.1)     # hall | living
wall([[14.75,-9.05],[14.75,-11.2]], 0.0)    # kitchen open to living
wall([[10.9,-9.05],[14.75,-9.05]], 0.1)      # hall | bath1/kitchen
wall([[12.975,-9.05],[12.975,-11.2]], 0.1)  # bath1 | kitchen
wall([[18.35,-7.75],[18.35,-13.15]], 0.1)     # living | bedroom
wall([[21.5,-7.75],[21.5,-11.2]], 0.1)      # bedroom | bath2
wall([[25.5,-7.75],[25.5,-11.2]], 0.15)      # U1 | U2

# U2 (unit 5) mirror u' = 36.3 - u of U0
wall([[32.95,-7.75],[32.95,-13.15]], 0.1)
wall([[29.6,-7.75],[29.6,-9.05]], 0.1)
wall([[29.45,-9.05],[29.45,-11.2]], 0.0)
wall([[26.55,-9.05],[29.6,-9.05]], 0.1)
wall([[26.55,-7.75],[26.55,-9.05]], 0.1)
wall([[27.6,-9.05],[27.6,-11.2]], 0.1)

# labels (uv, type, unit)
L = [
 ((5.8,-3.0),'living',2), ((3.35,-1.6),'kitchen',2), ((1.4,-1.6),'storeroom',2),
 ((2.0,-5.5),'bedroom',2), ((5.8,-6.8),'bathroom',2),
 ((11.0,-4.6),'kitchen',0), ((14.8,-4.6),'living',0), ((18.9,-5.6),'corridor',0),
 ((18.5,-3.8),'bathroom',0), ((22.0,-4.6),'bedroom',0), ((25.4,-4.6),'storeroom',0), ((18.0,-1.9),'balcony',0),
 ((30.4,-3.0),'living',4), ((32.9,-1.6),'kitchen',4), ((34.9,-1.6),'storeroom',4),
 ((34.3,-5.5),'bedroom',4), ((30.4,-6.8),'bathroom',4),
 ((1.7,-10.4),'bedroom',1), ((5.0,-10.4),'living',1), ((8.6,-8.4),'corridor',1),
 ((7.7,-10.1),'kitchen',1), ((9.8,-10.1),'bathroom',1),
 ((12.6,-8.4),'corridor',3), ((11.9,-10.1),'bathroom',3), ((13.8,-10.1),'kitchen',3),
 ((16.5,-10.4),'living',3), ((19.9,-10.4),'bedroom',3), ((23.5,-9.4),'bathroom',3),
 ((28.0,-8.4),'corridor',5), ((26.5,-10.1),'bathroom',5), ((28.6,-10.1),'kitchen',5),
 ((31.3,-10.4),'living',5), ((34.6,-10.4),'bedroom',5),
 ((18.0,-7.1),'corridor',None),
]

# doors (uv, width, kind)
D = [
 ((7.68,-2.7),1.0,'entrance'), ((28.71,-2.7),1.0,'entrance'),
 ((18.9,-6.43),1.0,'entrance'), ((10.2,-7.75),1.0,'entrance'),
 ((11.5,-7.75),1.0,'entrance'), ((28.0,-7.75),1.0,'entrance'),
 # BL
 ((3.95,-4.5),0.85,'room'), ((6.0,-5.85),0.85,'room'), ((1.4,-3.35),0.85,'room'),
 # BR
 ((32.42,-4.5),0.85,'room'), ((30.5,-5.85),0.85,'room'), ((34.9,-3.35),0.85,'room'),
 # BM
 ((17.45,-5.6),0.85,'room'), ((19.65,-5.6),0.85,'room'), ((17.95,-4.92),0.85,'room'),
 ((24.45,-4.5),0.85,'room'), ((14.5,-2.77),0.9,'room'), ((21.5,-2.77),0.9,'room'),
 # U0
 ((3.25,-10.0),0.85,'room'), ((6.7,-8.4),0.85,'room'), ((9.25,-9.05),0.85,'room'),
 # U1
 ((14.75,-8.4),0.85,'room'), ((12.45,-9.05),0.85,'room'),
 ((18.35,-10.0),0.85,'room'), ((21.5,-9.5),0.85,'room'),
 # U2
 ((32.95,-10.0),0.85,'room'), ((29.6,-8.4),0.85,'room'), ((27.1,-9.05),0.85,'room'),
]

def build():
    walls = [{'path':[uv2xy(u,v) for u,v in pts], 'thickness':t} for pts,t in W]
    labels = [{'at':list(uv2xy(*p)), 'type':ty, **({} if un is None else {'unit':un})} for p,ty,un in L]
    doors = [{'at':list(uv2xy(*p)), 'width':w, 'kind':k} for p,w,k in D]
    return {'facade':FACADE, 'walls':walls, 'labels':labels, 'doors':doors}

def simulate(doc):
    outline = Polygon(OUTLINE)
    bands = [outline.difference(outline.buffer(-FACADE))]
    for w in doc['walls']:
        ls = LineString(w['path'])
        t = w['thickness'] if w['thickness'] > 0 else 0.001
        bands.append(ls.buffer(t/2, cap_style=2, join_style=2))
    for c in CORES:
        bands.append(Polygon(c))
    solid = unary_union(bands)
    free = outline.difference(solid)
    comps = list(free.geoms) if isinstance(free, MultiPolygon) else [free]
    res = []
    for lab in doc['labels']:
        p = Point(lab['at'])
        hit = [c for c in comps if c.contains(p)]
        if not hit:
            res.append((lab, None, 0.0)); continue
        c = max(hit, key=lambda g:g.area)
        res.append((lab, c, c.area))
    return comps, res

def metrics(poly):
    r = poly.minimum_rotated_rectangle
    xs = list(r.exterior.coords)
    e = [math.dist(xs[i], xs[i+1]) for i in range(4)]
    short, long = min(e[0],e[1]), max(e[0],e[1])
    return short, long, poly.area/(short*long)

if __name__ == '__main__':
    doc = build()
    comps, res = simulate(doc)
    nets = {}
    print('spaces:', len(comps), 'unlabeled area:',
          round(sum(c.area for c in comps if not any(cc is c for _,cc,_ in res)),2))
    for lab, c, a in res:
        if c is None:
            print('LABEL IN WALL/MISSING:', lab); continue
        s,l,f = metrics(c)
        un = lab.get('unit')
        print(f"u{un} {lab['type']:9s} area={a:6.2f} short={s:5.2f} long={l:5.2f} fill={f:.3f}")
        if un is not None and lab['type']!='balcony':
            nets[un] = nets.get(un,0)+a
    targets = {0:54,1:45,2:53,3:54,4:53,5:44}
    for un in sorted(nets):
        t = targets[un]
        ok = 0.9*t <= nets[un] <= 1.1*t
        print(f"unit {un}: net={nets[un]:.2f} target={t} {'OK' if ok else 'FAIL'}")
    tot = sum(c.area for c in comps)
    print('covered fraction (spaces only):', round(tot/Polygon(OUTLINE).area,3))
    with open('layout.json','w') as f:
        json.dump(doc, f)
