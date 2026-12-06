import json
from shapely.geometry import Polygon, LineString, Point, box, MultiPolygon
from shapely.ops import unary_union
from gen import (OUT, CORES, FACADE, band, core_walls, shell_walls, clean,
                 stair_elev, south_shafts, north_shafts)

P = dict(Wc=5.41, Ec=15.93, X1=8.85, X2=12.78, Y1=13.24, Y2=10.57)

IW = []
CUR=[0.15]
def w(path, t=None): IW.append((path, CUR[0] if t is None else t))

# ---------------- unit 0 (SW, 3.5) ----------------
CUR[0]=0.18
w([[3.6,0.3],[3.6,7.6]])            # beds | hall strip/kitchen
w([[0.3,4.0],[3.6,4.0]])            # bed1 | bed2
w([[0.3,7.6],[3.6,7.6]])            # bed2 | living
w([[5.2,0.3],[5.2,5.6]])            # hall strip | kitchen/bath/storage
w([[5.2,3.6],[8.85,3.6]])           # kitchen | bath+storage
w([[7.0,3.6],[7.0,5.6]])            # bath | storage
w([[5.2,5.6],[8.85,5.6]])           # bath/storage | hall east
w([[3.6,7.6],[5.41,7.6]],0)         # hall | living (open plan separator)

# ---------------- unit 1 (SE, 4.5) ----------------
CUR[0]=0.14
w([[11.0,0.3],[11.0,5.4]])          # kitchen | bed1/storage
w([[8.85,5.4],[10.35,5.4]])         # kitchen | wc
w([[10.35,5.4],[10.35,7.6]])        # wc | shaft A ring
w([[11.0,4.0],[17.6,4.0]])          # bed1/bed2 | hall/storage
w([[14.4,0.3],[14.4,4.0]])          # bed1 | bed2
w([[17.6,0.3],[17.6,6.0]])          # bed2 | living
w([[17.6,6.0],[21.0,6.0]])          # living | bath2
w([[18.4,6.0],[18.4,8.33]])         # bath2 | hall strip
w([[12.66,4.0],[12.66,5.4]])        # hall west | storage
w([[14.4,4.0],[14.4,5.4]])          # storage | hall main
w([[11.0,5.4],[14.4,5.4]])          # storage/hall | bath1
w([[14.4,5.4],[14.4,8.33]])         # bath1 | hall
w([[15.93,8.33],[20.9,8.33]])       # bed3 | strip
# bath1 = x11.02-14.4 y5.4-8.33 around shaft C ; wc x8.85-10.35 y5.4-7.6

# ---------------- unit 2 (NW, 4.5) ----------------
CUR[0]=0.15
w([[0.3,16.3],[8.6,16.3]])          # bed2 | hall band
w([[5.41,13.24],[5.41,16.3]])       # bed2 east (on corridor west wall line)
w([[0.3,17.5],[5.2,17.5]])          # bed3 | hall band
w([[3.6,17.5],[3.6,20.3]])          # bed3 | living
w([[0.3,20.3],[3.6,20.3]])          # bed3 | living
w([[5.2,17.5],[5.2,23.6]])          # living | hall2/kitchen
w([[5.2,20.3],[12.78,20.3]])        # hall2 | kitchen/bed1
w([[8.6,16.3],[8.6,18.0]])          # hall2 | bath2
w([[8.6,18.0],[10.29,18.0]])        # bath2 | hall (stop at shaft B ring)
w([[10.96,16.3],[10.96,20.3]])      # bath1/storage west (shaft B ring face)
w([[8.6,20.3],[8.6,23.6]])          # kitchen | bed1

# ---------------- unit 3 (NE, 3.5) ----------------
CUR[0]=0.2
w([[12.78,19.6],[16.4,19.6]])       # bed1 | hall
w([[16.4,19.0],[16.4,23.6]])        # bed1 | living
w([[16.4,19.0],[21.0,19.0]])        # living | bath/hall
w([[17.6,13.4],[17.6,19.0]])        # hall east | kitchen/bath
w([[17.6,16.6],[21.0,16.6]])        # kitchen | bath
w([[15.93,13.4],[20.9,13.4]])       # bed2 | hall/kitchen
w([[12.78,15.5],[15.93,15.5]])      # hall | corridor (on corridor wall line)

def all_walls():
    return core_walls() + shell_walls(**P) + IW

def compute():
    walls = all_walls()
    interior = OUT.buffer(-FACADE, join_style=2)
    bands = unary_union([band(p,t) for p,t in walls if t>0] + CORES)
    f = interior.difference(bands)
    polys = list(f.geoms) if isinstance(f,MultiPolygon) else [f]
    from shapely.ops import split
    zeros = [LineString(p) for p,t in walls if t==0]
    out=[]
    for p in polys:
        parts=[p]
        for z in zeros:
            nxt=[]
            for q in parts:
                if q.intersects(z):
                    try: nxt.extend(split(q,z).geoms)
                    except Exception: nxt.append(q)
                else: nxt.append(q)
            parts=nxt
        out.extend(parts)
    return walls, out, interior

LABELS = [
 ([2.0,2.0],'bedroom',0), ([2.0,5.8],'bedroom',0),
 ([7.0,2.0],'kitchen',0), ([6.1,4.6],'bathroom',0), ([7.9,4.6],'storeroom',0),
 ([4.4,6.5],'corridor',0), ([2.5,10.5],'living',0),
 ([9.9,2.5],'kitchen',1), ([9.6,6.5],'bathroom',1),
 ([12.7,2.0],'bedroom',1), ([16.0,2.0],'bedroom',1),
 ([19.3,3.0],'living',1), ([19.6,7.1],'bathroom',1),
 ([13.5,6.8],'bathroom',1), ([13.5,4.7],'storeroom',1), ([11.8,4.7],'corridor',1),
 ([15.8,6.5],'corridor',1), ([18.5,9.4],'bedroom',1),
 ([2.8,14.7],'bedroom',2), ([2.0,18.9],'bedroom',2),
 ([2.0,21.9],'living',2), ([6.9,21.9],'kitchen',2), ([10.7,21.9],'bedroom',2),
 ([11.9,17.5],'bathroom',2), ([9.4,17.1],'bathroom',2),
 ([6.5,16.9],'corridor',2),
 ([14.5,21.5],'bedroom',3), ([18.7,21.2],'living',3),
 ([18.5,12.0],'bedroom',3), ([19.3,15.2],'kitchen',3), ([19.3,17.8],'bathroom',3),
 ([14.5,17.5],'corridor',3),
 ([13.5,11.9],'corridor',None),
]

DOORS = [
 ([7.0,7.6],0.95,'entrance'),
 ([15.0,8.33],0.95,'entrance'),
 ([7.0,16.3],0.95,'entrance'),
 ([14.0,15.5],0.95,'entrance'),
 ([9.0,9.73],1.0,'room'),          # stair -> corridor
 ([12.11,11.9],0.9,'room'),         # elevator -> corridor
 # unit 0
 ([3.6,2.0],0.8,'room'),
 ([3.6,6.0],0.8,'room'),
 ([5.2,2.0],0.8,'room'),
 ([6.1,5.6],0.7,'room'),
 ([7.9,5.6],0.7,'room'),
 ([4.4,7.6],0.9,'room'),
 # unit 1
 ([11.8,4.0],0.8,'room'),
 ([16.0,4.0],0.8,'room'),
 ([17.6,5.0],0.8,'room'),
 ([18.4,7.2],0.7,'room'),
 ([14.4,6.5],0.8,'room'),
 ([12.66,4.7],0.7,'room'),
 ([14.4,4.7],0.7,'room'),
 ([11.0,4.7],0.8,'room'),
 ([9.6,5.4],0.7,'room'),
 ([17.0,8.33],0.8,'room'),
 # unit 2
 ([3.0,16.3],0.8,'room'),
 ([2.0,17.5],0.8,'room'),
 ([5.2,19.0],0.8,'room'),
 ([6.9,20.3],0.8,'room'),
 ([10.0,20.3],0.8,'room'),
  ([9.4,18.0],0.7,'room'),
 ([10.96,19.7],0.7,'room'),
 # unit 3
 ([14.5,19.6],0.8,'room'),
 ([17.0,19.0],0.8,'room'),
 ([17.6,15.2],0.8,'room'),
 ([17.6,17.8],0.7,'room'),
 ([16.8,13.4],0.8,'room'),
]

def face_of(polys, pt):
    for i,p in enumerate(polys):
        if p.contains(Point(pt)): return i
    return None

if __name__=='__main__':
    walls, polys, interior = compute()
    print('faces:', len(polys))
    lab_of={}
    ok=True
    for i,p in enumerate(polys):
        hits=[j for j,(at,ty,u) in enumerate(LABELS) if p.contains(Point(at))]
        if len(hits)>1:
            print('MULTI LABEL', [LABELS[j] for j in hits], round(p.area,2)); ok=False
        elif len(hits)==1:
            lab_of[i]=hits[0]
        elif p.area>0.05:
            print('UNLABELED', round(p.area,3), [round(v,2) for v in p.bounds]); ok=False
    nets={}
    for i,j in lab_of.items():
        at,ty,u=LABELS[j]
        if u is not None and ty!='balcony':
            nets[u]=nets.get(u,0)+polys[i].area
    print('nets', {k:round(v,2) for k,v in sorted(nets.items())})
    # door adjacency
    adj={}
    for at,wd,k in DOORS:
        if at in ([9.0,9.73],[12.11,11.9]): continue  # core doors
        best=None
        for d in ((0.25,0),(0,0.25)):
            a=face_of(polys,(at[0]-d[0],at[1]-d[1])); b=face_of(polys,(at[0]+d[0],at[1]+d[1]))
            if a is not None and b is not None and a!=b:
                best=(a,b); break
        if best is None:
            print('DOOR FAIL', at, k); ok=False
        else:
            adj.setdefault(best[0],set()).add(best[1]); adj.setdefault(best[1],set()).add(best[0])
    # connectivity from public corridor
    corr=face_of(polys,(13.5,11.9))
    seen={corr}; stack=[corr]
    while stack:
        n=stack.pop()
        for m in adj.get(n,()):
            if m not in seen: seen.add(m); stack.append(m)
    for i,j in lab_of.items():
        if i not in seen:
            print('UNREACHABLE', LABELS[j]); ok=False
    print('OK' if ok else 'PROBLEMS')
