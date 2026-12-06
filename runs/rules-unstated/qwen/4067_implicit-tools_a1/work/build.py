import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, polygonize
from shapely import affinity

data = json.load(open('/home/agent/work/input.json'))
outline_pts = np.array(data['outline'])
OUTLINE = Polygon(outline_pts)

u = np.array([5.5-21.45, 35.3-2.74]); u /= np.linalg.norm(u)
v = np.array([u[1], -u[0]])
origin = np.array([16.14, 0.0])
R = np.stack([u, v])
def to_local(p):
    p = np.atleast_2d(np.asarray(p, dtype=float))
    return (p - origin) @ R.T
def to_global(q):
    q = np.atleast_2d(np.asarray(q, dtype=float))
    return q @ R + origin

OUTLINE_L = Polygon(to_local(outline_pts))
CORES = [Polygon(to_local(c['polygon'])) for c in data['cores']]
FACADE = 0.3
INNER = OUTLINE_L.buffer(-FACADE)

# ---------------- layout parameters (local frame) ----------------
# corridor spine t in [4.55,5.95], shifted up to [5.2,6.6] for s in [13,25.5],
# dipped to [4.55,5.70] below stair1 s in [25.5,28.9].
# stub extends to bottom-end facade (into the bump).
S_A1 = 8.4      # U5 / U2 split on side A
S_A2 = 21.0     # U2 / U0 split on side A
S_BMID = 19.0   # not used (B middle is one unit)
CORR_END = 30.7 # right end of public corridor
STAIR2_L, STAIR2_R = 9.05, 11.46
STAIR1_L, STAIR1_R = 26.43, 28.84

walls = []   # (path_local, thickness)
labels = []  # (point_local, type, unit_or_None)
doors = []   # (point_local, width, kind)

def W(path, th):
    walls.append((np.array(path, dtype=float), th))
def L(pt, typ, unit=None):
    labels.append((np.array(pt, dtype=float), typ, unit))
def D(pt, w, kind):
    doors.append((np.array(pt, dtype=float), w, kind))

# ---- corridor boundary walls ----
# lower wall (corridor / side-A units), runs to bottom facade and to top end
W([[-1.2,4.55],[13.0,4.55],[13.0,5.45],[25.5,5.45],[25.5,4.55],[36.9,4.55]], 0.2)
# upper wall (corridor / side-B units & stairs); gaps at stair openings
W([[4.3,5.95],[STAIR2_L,5.95]], 0.2)                      # stub -> stair2 left
W([[STAIR2_R,5.95],[13.0,5.95],[13.0,6.85],[25.5,6.85],[25.5,5.70],[STAIR1_L,5.70]], 0.2)
W([[STAIR1_R,5.70],[28.9,5.70],[28.9,5.95],[CORR_END,5.95]], 0.2)
# corridor right end wall
W([[CORR_END,4.55],[CORR_END,5.95]], 0.2)
# stair2 lower edge wall where corridor is below (close sliver) - corridor open to stair
# (no wall between corridor and stair cores: public/public)

# ---- demising walls side A ----
W([[S_A1,-0.6],[S_A1,4.55]], 0.2)     # U5 | U2
W([[S_A2,-0.8],[S_A2,5.45]], 0.2)      # U2 | U0

# ---- demising walls side B / around stairs ----
W([[STAIR2_L,5.95],[STAIR2_L,12.2]], 0.2)   # U0(B-bottom) | stair2 & corridor
W([[STAIR2_R,5.95],[STAIR2_R,12.2]], 0.2)   # stair2 | U3(B-middle)
W([[STAIR1_L,5.70],[STAIR1_L,12.2]], 0.2)   # U3 | stair1
W([[STAIR1_R,5.70],[STAIR1_R,12.2]], 0.2)   # stair1 | U4(B-top)
# shaft ring (inside U0)
sh = np.array(data['cores'][2]['polygon'])
shl = to_local(sh)
c = shl.mean(axis=0)
ring = (shl - c)*1.0 + c  # expand slightly
ring = np.array([c + (p-c)*(1+0.05/np.linalg.norm(p-c)) for p in shl])
W(np.vstack([ring, ring[0]]), 0.1)

# ================= UNIT 5  (1.5, 32)  A-bottom s[0,8] =================
W([[4.6,-0.6],[4.6,4.55]], 0.1)
W([[4.6,2.9],[8.4,2.9]], 0.1)
W([[6.3,-0.6],[6.3,2.9]], 0.1)
L([2.4,2.3],'living',5)
L([6.2,3.7],'corridor',5)
L([5.4,1.5],'kitchen',5)
L([7.1,1.5],'bathroom',5)
D([7.0,4.55],0.9,'entrance')
D([4.6,3.7],0.8,'room')
D([5.4,2.9],0.8,'room')
D([7.1,2.9],0.8,'room')

# ================= UNIT 2  (2.5, 51)  A-middle s[8,21] =================
W([[11.8,-0.8],[11.8,4.55]], 0.1)
W([[13.0,-0.8],[13.0,5.45]], 0.1)
W([[18.3,-0.6],[18.3,5.45]], 0.1)
W([[18.3,2.7],[21.0,2.7]], 0.1)
L([9.9,2.9],'bedroom',2)
L([12.4,3.0],'corridor',2)
L([15.6,3.0],'living',2)
L([19.7,3.9],'kitchen',2)
L([19.7,1.5],'bathroom',2)
D([12.4,4.55],0.9,'entrance')
D([11.8,3.0],0.8,'room')
D([13.0,3.0],0.8,'room')
D([18.3,3.9],0.8,'room')
D([18.3,1.5],0.8,'room')

# ================= UNIT 0  (3.5, 60)  A-top s[21,36.5] =================
W([[27.0,-0.8],[27.0,4.55]], 0.1)        # living | hall/bed1
W([[27.0,3.5],[33.6,3.5]], 0.1)          # hall | bed1/bed2
W([[30.6,-0.8],[30.6,3.5]], 0.1)         # bed1 | bed2
W([[33.6,-0.8],[33.6,4.55]], 0.1)        # bed2/hall | kitchen/bath
W([[33.6,2.0],[36.9,2.0]], 0.1)          # kitchen | bath
L([24.5,3.0],'living',0)
L([30.0,3.95],'corridor',0)
L([28.8,1.9],'bedroom',0)
L([32.1,1.9],'bedroom',0)
L([34.9,3.2],'kitchen',0)
L([34.9,1.1],'bathroom',0)
D([27.6,4.55],0.9,'entrance')
D([27.0,3.95],0.8,'room')
D([28.8,3.5],0.8,'room')
D([32.1,3.5],0.8,'room')
D([33.6,3.95],0.8,'room')
D([34.9,2.0],0.8,'room')

# ================= UNIT 1  (2.5, 50)  B-bottom s[0,9.05] t[6,11.6] =================
W([[4.3,4.55],[4.3,12.2]], 0.2)          # living | hall/bedroom (also stub end)
W([[4.3,7.25],[9.05,7.25]], 0.1)         # hall | bedroom/kitchen/bath
W([[7.4,7.25],[7.4,12.2]], 0.1)          # bedroom | kitchen/bath
W([[7.4,9.3],[9.05,9.3]], 0.1)           # kitchen | bath
L([2.3,9.0],'living',1)
L([5.5,6.6],'corridor',1)
L([5.8,9.3],'bedroom',1)
L([8.2,8.3],'kitchen',1)
L([8.2,10.3],'bathroom',1)
D([5.0,5.95],0.9,'entrance')
D([4.3,6.6],0.8,'room')
D([5.8,7.25],0.8,'room')
D([8.2,7.25],0.8,'room')
D([7.4,10.3],0.8,'room')

# ================= UNIT 3  (3.5, 64)  B-middle s[11.46,26.43] =================
W([[15.6,6.85],[15.6,12.2]], 0.1)
W([[20.8,6.85],[20.8,12.2]], 0.1)
W([[23.6,6.85],[23.6,12.2]], 0.1)
W([[23.6,8.9],[26.43,8.9]], 0.1)
L([13.5,9.0],'bedroom',3)
L([18.2,9.0],'living',3)
L([22.2,9.0],'bedroom',3)
L([25.0,10.2],'kitchen',3)
L([25.0,7.6],'bathroom',3)
D([12.4,5.95],0.9,'entrance')
D([15.6,9.5],0.8,'room')
D([20.8,9.5],0.8,'room')
D([23.6,10.2],0.8,'room')
D([23.6,7.6],0.8,'room')

# ================= UNIT 4  (2.5, 42)  B-top s[28.84,36.5] + band =================
W([[33.0,6.05],[33.0,12.2]], 0.1)        # living | bedroom/kitchen
W([[33.0,7.6],[36.9,7.6]], 0.1)          # bedroom | kitchen
W([[30.7,6.05],[30.7,7.6]], 0.1)         # hall | living
W([[28.94,7.6],[30.7,7.6]], 0.1)         # hall | living
W([[32.6,4.65],[32.6,5.95]], 0.1)        # bath | band-hall
W([[30.7,5.95],[32.6,5.95]], 0.1)        # bath top
L([31.0,9.5],'living',4)
L([34.6,9.5],'bedroom',4)
L([34.6,6.8],'kitchen',4)
L([29.8,6.8],'corridor',4)
L([31.6,5.3],'bathroom',4)
D([29.6,5.95],0.9,'entrance')
D([30.0,7.6],0.8,'room')
D([33.0,9.5],0.8,'room')
D([33.0,6.8],0.8,'room')
D([32.6,5.3],0.8,'room')

# public corridor label
L([18.0,5.9],'corridor')

# ---------------- build & measure ----------------
def build_bands(walls):
    bands=[]
    for path,th in walls:
        if th<=0: continue
        ls=LineString(path)
        bands.append(ls.buffer(th/2, cap_style=2, join_style=2))
    return unary_union(bands)

def measure(verbose=True):
    bands=build_bands(walls)
    core_u=unary_union(CORES)
    facade_band=OUTLINE_L.difference(INNER)
    occupied=unary_union([bands,core_u,facade_band]).intersection(OUTLINE_L)
    clear=OUTLINE_L.difference(occupied)
    comps=[]
    if clear.geom_type=='Polygon': comps=[clear]
    else: comps=[g for g in clear.geoms if g.geom_type=='Polygon']
    res={}
    unlabeled=[]
    for comp in comps:
        hit=None
        for pt,typ,unit in labels:
            if comp.contains(Point(pt)):
                hit=(typ,unit); break
        if hit is None:
            unlabeled.append(comp)
        else:
            res.setdefault(hit,[]).append(comp)
    tot={}
    if verbose:
        print('=== rooms ===')
        for (typ,unit),cs in sorted(res.items(), key=lambda kv:(kv[0][1] is None, kv[0][1] if kv[0][1] is not None else -1, kv[0][0])):
            a=sum(c.area for c in cs)
            print(f'unit {unit} {typ:10s} {a:6.2f}  ({len(cs)} comp)')
            if unit is not None: tot[unit]=tot.get(unit,0)+a
        print('--- unit totals vs target ---')
        for p in data['programme']:
            ui=p['unit_index']; got=tot.get(ui,0)
            print(f"unit {ui}: {got:6.2f} / {p['net_area']}  ({100*(got-p['net_area'])/p['net_area']:+.1f}%)")
        unlab_area=sum(c.area for c in unlabeled)
        print(f'unlabeled clear area: {unlab_area:.2f} in {len(unlabeled)} comps')
        for c in sorted(unlabeled,key=lambda c:-c.area):
            if c.area>0.25: print('   unlabeled',round(c.area,2),'centroid',np.array(c.centroid.coords[0]).round(2))
        room_area=sum(c.area for cs in res.values() for c in cs)
        print(f'coverage: {(occupied.area+room_area)/OUTLINE_L.area*100:.2f}%')
    return res, unlabeled, tot

def door_rect(pt, width):
    p=np.asarray(pt,dtype=float)
    best=None; bd=1e9
    for path,th in walls:
        if th<=0: continue
        for a,b in zip(path[:-1],path[1:]):
            ab=b-a; L2=ab@ab
            if L2<1e-9: continue
            t=np.clip((p-a)@ab/L2,0,1)
            q=a+t*ab; d=np.linalg.norm(p-q)
            if d<bd: bd=d; best=(ab/np.sqrt(L2),th)
    if best is None or bd>0.15: return None
    d,th=best; n=np.array([-d[1],d[0]])
    hw=width/2; hd=th/2+0.12
    corners=[p-d*hw-n*hd,p+d*hw-n*hd,p+d*hw+n*hd,p-d*hw+n*hd]
    return Polygon(corners)

def connectivity():
    bands=build_bands(walls)
    cuts=[door_rect(pt,w) for pt,w,k in doors]
    cuts=[c for c in cuts if c is not None]
    bands_cut=bands.difference(unary_union(cuts)) if cuts else bands
    occupied=unary_union([bands_cut,unary_union(CORES),OUTLINE_L.difference(INNER)]).intersection(OUTLINE_L)
    clear=OUTLINE_L.difference(occupied)
    comps=[clear] if clear.geom_type=='Polygon' else [g for g in clear.geoms if g.geom_type=='Polygon']
    pub=None
    comp_of={}
    for i,c in enumerate(comps):
        for pt,typ,unit in labels:
            if c.contains(Point(pt)):
                comp_of[(typ,unit)]=i
                if unit is None and typ=='corridor': pub=i
    ok=True
    for unit in range(data['units']):
        ids={comp_of.get((typ,unit)) for typ,un in comp_of if un==unit}
        if None in ids or len(ids)!=1 or pub not in ids:
            ok=False
            print(f'  CONNECTIVITY FAIL unit {unit}: comps {ids} pub {pub}')
    print('connectivity:', 'OK' if ok else 'FAIL', '| public corridor comp', pub)
    return ok

def export(path='/home/agent/work/layout.json'):
    out={'facade':FACADE,'walls':[],'labels':[],'doors':[]}
    for p,th in walls:
        g=to_global(p)
        g=np.round(g,2)
        # drop consecutive duplicates
        pts=[g[0].tolist()]
        for q in g[1:]:
            if q.tolist()!=pts[-1]: pts.append(q.tolist())
        if len(pts)>=2:
            out['walls'].append({'path':pts,'thickness':round(th,2)})
    for pt,typ,unit in labels:
        g=np.round(to_global(pt)[0],2).tolist()
        lab={'at':g,'type':typ}
        if unit is not None: lab['unit']=unit
        out['labels'].append(lab)
    for pt,w,k in doors:
        g=np.round(to_global(pt)[0],2).tolist()
        out['doors'].append({'at':g,'width':round(w,2),'kind':k})
    json.dump(out,open(path,'w'))
    print('wrote',path,'walls',len(out['walls']),'labels',len(out['labels']),'doors',len(out['doors']))

if __name__=='__main__':
    measure()
    connectivity()
    export()
