import json, math
import numpy as np
from shapely.geometry import Polygon, Point, LineString, MultiLineString
from shapely.ops import unary_union, transform as shp_transform
from shapely import affinity

DATA = json.loads(open('/home/agent/work/prompt.md').read().split('```json')[1].split('```')[0])
OUTLINE = Polygon(DATA['outline'])
P0 = np.array([11.32, 1.7])
e1 = np.array([-11.07, 25.24]); e1 /= np.linalg.norm(e1)
e2 = np.array([e1[1], -e1[0]])
R = np.array([e1, e2])  # rows; sw = R @ (xy-P0)

def to_xy(s, w):
    p = P0 + s*e1 + w*e2
    return [round(float(p[0]), 2), round(float(p[1]), 2)]

def xy_to_sw(x, y):
    d = np.array([x, y]) - P0
    return (float(e1 @ d), float(e2 @ d))

FACADE = 0.3
INTERIOR_XY = OUTLINE.buffer(-FACADE, join_style=2)
# interior in sw coords (isometry)
def inv_vec(x, y, z=None):
    x = np.asarray(x); y = np.asarray(y)
    dx = x - P0[0]; dy = y - P0[1]
    s = e1[0]*dx + e1[1]*dy
    w = e2[0]*dx + e2[1]*dy
    return (s, w)
INTERIOR_SW = shp_transform(inv_vec, INTERIOR_XY)

# ---- parameters ----
P = dict(s0=4.7, s0e=3.9, s1w=20.7, s1e=22.6, wU0E=7.005, wCOR=11.6,
         h0=5.83, p2=14.75)
s0=P['s0']; s0e=P['s0e']; s1w=P['s1w']; s1e=P['s1e']; wU0E=P['wU0E']; wCOR=P['wCOR']; h0=P['h0']; p2=P['p2']
STAIR_W=7.08; STAIR_E=9.86; STAIR_S=11.52; STAIR_N=16.89
E1_S=8.379; E1_N=9.723; E1_W=7.759; E1_E=9.178
E2_S=18.712; E2_N=19.97; E2_W=7.086; E2_E=9.845

CELLS = {}  # name -> dict(poly=(s0,s1,w0,w1), type, unit)
def cell(name, s_a, s_b, w_a, w_b, typ, unit):
    CELLS[name] = dict(rect=(s_a, s_b, w_a, w_b), type=typ, unit=unit,
                       poly=Polygon([(s_a,w_a),(s_b,w_a),(s_b,w_b),(s_a,w_b)]))

# UNIT 0 (west middle)
def cell_poly(name, pts, typ, unit):
    CELLS[name] = dict(rect=None, type=typ, unit=unit, poly=Polygon(pts))
cell_poly('u0_living', [(s0,-0.5),(8.0,-0.5),(8.0,wU0E),(5.8,wU0E),(5.8,9.86),(s0,9.86)], 'living', 0)
cell('u0_kitchen', 8.0, 10.4, -0.5, h0, 'kitchen', 0)
cell('u0_hall', 8.0, s1w, h0, wU0E, 'corridor', 0)
cell('u0_bath', 10.4, 12.4, -0.5, 3.4, 'bathroom', 0)
cell('u0_store', 10.4, 12.4, 3.4, h0, 'storeroom', 0)
cell('u0_b1', 12.4, 15.2, -0.5, h0, 'bedroom', 0)
cell('u0_b2', 15.2, 18.0, -0.5, h0, 'bedroom', 0)
cell('u0_b3', 18.0, s1w, -0.5, h0, 'bedroom', 0)
# UNIT 2 (east middle)
cell('u2_living', s0e, 9.5, wCOR, 17.5, 'living', 2)
cell('u2_kitchen', 9.5, 12.0, wCOR, p2, 'kitchen', 2)
cell('u2_hall', 9.5, 12.0, p2, 17.5, 'corridor', 2)
cell('u2_pass', 12.0, 20.0, p2, 17.5, 'corridor', 2)
cell('u2_b1', 12.0, 15.6, wCOR, p2, 'bedroom', 2)
cell('u2_b2', 15.6, 20.0, wCOR, p2, 'bedroom', 2)
cell('u2_bath', 20.0, s1e, wCOR, 13.8, 'bathroom', 2)
cell('u2_store', 20.0, s1e, 13.8, 17.5, 'storeroom', 2)
# UNIT 3 (south)
cell('u3_living', -1.6, 1.0, -1.6, 7.0, 'living', 3)
cell('u3_bA', 1.0, s0, -1.6, 7.0, 'bedroom', 3)
cell('u3_kitchen', -1.6, 1.5, 7.0, 11.55, 'kitchen', 3)
cell('u3_hall', 1.5, s0, 7.0, 11.55, 'corridor', 3)
cell('u3_bB', -1.6, 1.85, 11.55, 17.6, 'bedroom', 3)
cell('u3_bath', 1.85, s0e, 11.55, 14.3, 'bathroom', 3)
cell('u3_store', 1.85, s0e, 14.3, 17.6, 'storeroom', 3)
# UNIT 1 (north): two bedrooms west, one east + living/kitchen east
cell('u1_bW1', s1w, 24.4, -1.6, 3.65, 'bedroom', 1)
cell('u1_bW2', s1w, 24.4, 3.65, 7.005, 'bedroom', 1)
cell('u1_bathW', 24.4, 28.6, -1.6, 3.65, 'bathroom', 1)
cell('u1_storeW', 24.4, 28.6, 3.65, 7.005, 'storeroom', 1)
cell('u1_hall', s1e, 23.9, 7.005, 12.5, 'corridor', 1)
cell('u1_bE1', s1e, 25.3, 12.5, 17.6, 'bedroom', 1)
cell('u1_living', 23.9, 28.6, 7.005, 12.5, 'living', 1)
cell('u1_kitchen', 25.3, 28.6, 12.5, 17.6, 'kitchen', 1)
# PUBLIC CORRIDOR
cell('c_spine', s0, s1e, 9.86, wCOR, 'corridor', None)
cell('c_sbulge', 5.8, E1_S, 7.005, 9.86, 'corridor', None)
cell('c_midbulge', E1_N, STAIR_S, 7.005, 9.86, 'corridor', None)
cell('c_nbulge', STAIR_N, E2_S, 7.005, 9.86, 'corridor', None)
cell('c_topbulge', E2_N, s1e, 7.005, 9.86, 'corridor', None)
cell('c_e1niche', E1_S, E1_N, 7.005, E1_W, 'corridor', None)
cell('c_e1east', E1_S, E1_N, E1_E, 9.86, 'corridor', None)

CORES_SW = []
for c in DATA['cores']:
    pts = [xy_to_sw(x, y) for x, y in c['polygon']]
    CORES_SW.append((c['type'], Polygon(pts)))

OPEN = {frozenset(('u0_living','u0_kitchen')),
        frozenset(('u2_living','u2_kitchen')),
        frozenset(('u2_hall','u2_pass')),
        frozenset(('u1_living','u1_kitchen'))}

def occupant(pt):
    pt = Point(float(pt[0]), float(pt[1]))
    for i, (t, p) in enumerate(CORES_SW):
        if p.contains(pt):
            return ('core', i)
    for name, c in CELLS.items():
        if c['poly'].contains(pt):
            return ('cell', name)
    if INTERIOR_SW.contains(pt):
        return ('gap', None)
    return ('facade', None)

def gen_walls():
    lines = []
    for c in CELLS.values():
        lines.append(LineString(c['poly'].exterior.coords))
    for t, p in CORES_SW:
        lines.append(LineString(p.exterior.coords))
    noded = unary_union(lines)
    segs = list(noded.geoms) if hasattr(noded, 'geoms') else [noded]
    raw = []  # (pts_sw, thickness)
    for seg in segs:
        coords = list(seg.coords)
        for a, b in zip(coords[:-1], coords[1:]):
            a=np.array(a); b=np.array(b)
            mid=(a+b)/2; d=b-a; L=np.linalg.norm(d)
            if L < 1e-6: continue
            n=np.array([-d[1], d[0]])/L
            oA=occupant(mid+n*0.02); oB=occupant(mid-n*0.02)
            t=wall_type(oA,oB)
            if t is None: continue
            # core offset: shift away from core
            shift=np.array([0.,0.])
            if oA[0]=='core':
                shift = -n*(t/2+0.012)   # move away from core (core on +n side)
            elif oB[0]=='core':
                shift = n*(t/2+0.012)
            pa=a+shift; pb=b+shift
            raw.append(((tuple(pa),tuple(pb)), t, oA, oB))
    # merge collinear same-thickness segments sharing endpoints
    return merge(raw)

def wall_type(oA,oB):
    a,b=oA,oB
    if a[0]=='facade' or b[0]=='facade':
        return None
    if a[0]=='core' and b[0]=='core': return None
    if a[0]=='core' or b[0]=='core':
        return 0.15
    if a[0]=='gap' or b[0]=='gap':
        return 0.15
    # both cells
    ca=CELLS[a[1]]; cb=CELLS[b[1]]
    if ca['unit']==cb['unit']:
        if ca['unit'] is None: return None
        if frozenset((a[1],b[1])) in OPEN: return 0.0
        return 0.12
    return 0.15

def merge(raw):
    # group by thickness; build node graph; chain collinear
    from collections import defaultdict
    eps=1e-6
    def key(p): return (round(p[0],4), round(p[1],4))
    groups=defaultdict(list)
    for pts,t,oA,oB in raw:
        groups[t].append((key(pts[0]),key(pts[1]),pts))
    walls=[]
    for t,segs in groups.items():
        adj=defaultdict(list)
        for i,(ka,kb,pts) in enumerate(segs):
            adj[ka].append(i); adj[kb].append(i)
        used=[False]*len(segs)
        for i in range(len(segs)):
            if used[i]: continue
            used[i]=True
            ka,kb,pts=segs[i]
            chain=[np.array(pts[0]),np.array(pts[1])]
            # extend forward from kb
            cur=kb
            while True:
                nxt=None
                for j in adj[cur]:
                    if used[j]: continue
                    kj1,kj2,pj=segs[j]
                    other = kj2 if kj1==cur else kj1
                    # collinear check
                    v1=chain[-1]-chain[-2]; v2=np.array(pj[1])-np.array(pj[0])
                    if abs(v1[0]*v2[1]-v1[1]*v2[0])<1e-6:
                        nxt=j; break
                if nxt is None: break
                used[nxt]=True
                kj1,kj2,pj=segs[nxt]
                other = kj2 if kj1==cur else kj1
                chain.append(np.array(pj[1] if kj1==cur else pj[0]))
                cur=other
            # extend backward from ka
            cur=ka
            while True:
                nxt=None
                for j in adj[cur]:
                    if used[j]: continue
                    kj1,kj2,pj=segs[j]
                    v1=chain[0]-chain[1]; v2=np.array(pj[1])-np.array(pj[0])
                    if abs(v1[0]*v2[1]-v1[1]*v2[0])<1e-6:
                        nxt=j; break
                if nxt is None: break
                used[nxt]=True
                kj1,kj2,pj=segs[nxt]
                other = kj2 if kj1==cur else kj1
                chain.insert(0, np.array(pj[1] if kj1==cur else pj[0]))
                cur=other
            walls.append(([tuple(p) for p in chain], t))
    return walls

# ---- doors: (s, w, width, kind, along)  along 's': wall const w ; 'w': wall const s
DOORS = [
 (10.6, wU0E, 1.0, 'entrance', 's'),   # u0 entrance hall
 (9.0, h0, 0.85, 'room', 's'),         # u0 hall-kitchen
 (8.0, 6.4, 0.9, 'room', 'w'),         # u0 hall-living
 (10.4, 2.0, 0.8, 'room', 'w'),        # u0 kitchen-bath
 (11.4, h0, 0.8, 'room', 's'),         # u0 hall-store
 (13.8, h0, 0.85, 'room', 's'),        # u0 hall-b1
 (16.6, h0, 0.85, 'room', 's'),        # u0 hall-b2
 (19.4, h0, 0.85, 'room', 's'),        # u0 hall-b3
 (6.0, wCOR, 1.0, 'entrance', 's'),    # u2 entrance living
 (10.7, p2, 0.85, 'room', 's'),        # u2 hall-kitchen
 (13.8, p2, 0.85, 'room', 's'),        # u2 pass-b1
 (17.6, p2, 0.85, 'room', 's'),        # u2 pass-b2
 (20.0, 15.2, 0.8, 'room', 'w'),       # u2 pass-store
 (20.0, 12.6, 0.8, 'room', 'w'),       # u2 b2-bath
 (s0, 10.5, 1.0, 'entrance', 'w'),    # u3 entrance hall (s0 wall)
 (1.5, 9.3, 0.85, 'room', 'w'),        # u3 kitchen-hall
 (2.8, 7.0, 0.85, 'room', 's'),        # u3 hall-bA
 (2.8, 11.55, 0.8, 'room', 's'),       # u3 hall-bath
 (0.2, 7.0, 0.9, 'room', 's'),         # u3 living-kitchen
 (1.0, 3.0, 0.9, 'room', 'w'),         # u3 living-bA
 (0.2, 11.55, 0.9, 'room', 's'),       # u3 kitchen-bB
 (1.85, 12.9, 0.8, 'room', 'w'),        # u3 bB-bath
 (1.85, 15.6, 0.8, 'room', 'w'),        # u3 bB-store
 (s1e, 10.5, 1.0, 'entrance', 'w'),    # u1 entrance hall
 (23.9, 9.5, 0.9, 'room', 'w'),        # u1 hall-living
 (23.0, 7.005, 0.85, 'room', 's'),     # u1 hall-bW2
 (22.5, 3.65, 0.85, 'room', 's'),       # u1 bW2-bW1
 (24.4, 1.5, 0.85, 'room', 'w'),       # u1 bW1-bathW
 (24.4, 5.2, 0.85, 'room', 'w'),       # u1 bW2-storeW
 (24.5, 12.5, 0.9, 'room', 's'),       # u1 living-bE1
 (14.1, 10.247, 1.1, 'room', 's'),     # stair door
 (9.05, E1_E+0.087, 0.9, 'room', 's'), # elev1
 (19.3, E2_E+0.087, 0.9, 'room', 's'), # elev2
]

def build():
    walls = gen_walls()
    walls_xy=[{'path':[to_xy(s,w) for s,w in pts],'thickness':t} for pts,t in walls if len(pts)>=2]
    labels=[]
    for name,c in CELLS.items():
        if c['unit'] is None and name!='c_spine':
            continue
        inter=c['poly'].intersection(INTERIOR_SW)
        if inter.is_empty: continue
        if c['rect'] is None:
            rp=inter.representative_point(); cs,cw=rp.x,rp.y
        else:
            s_a,s_b,w_a,w_b=c['rect']
            cs=(s_a+s_b)/2; cw=(w_a+w_b)/2
            if not inter.contains(Point(cs,cw)):
                rp=inter.representative_point(); cs,cw=rp.x,rp.y
        lab={'at':to_xy(cs,cw),'type':c['type']}
        if c['unit'] is not None: lab['unit']=c['unit']
        labels.append(lab)
    doors_xy=[{'at':to_xy(s,w),'width':wd,'kind':k} for s,w,wd,k,a in DOORS]
    return {'facade':FACADE,'walls':walls_xy,'labels':labels,'doors':doors_xy}

def simulate(layout):
    bands=[]
    for wll in layout['walls']:
        t=wll['thickness']; ls=LineString(wll['path'])
        bands.append(ls.buffer(t/2 if t>0 else 0.002, cap_style=2, join_style=2))
    cores=[Polygon(c['polygon']) for c in DATA['cores']]
    free=INTERIOR_XY.difference(unary_union(bands)).difference(unary_union(cores))
    comps=[c for c in (free.geoms if hasattr(free,'geoms') else [free]) if c.area>0.05]
    res=[]
    for lab in layout['labels']:
        pt=Point(lab['at']); found=None
        for c in comps:
            if c.contains(pt): found=c;break
        res.append((lab, found.area if found else None))
    return comps,res

def connectivity(layout):
    # map door -> two cells by sampling perpendicular
    adj={n:set() for n in CELLS}
    for pair in OPEN:
        a,b=tuple(pair)
        adj[a].add(b); adj[b].add(a)
    for s,w,wd,k,a in DOORS:
        if a=='s': n=np.array([0.,1.])
        else: n=np.array([1.,0.])
        mid=np.array([s,w])
        oA=occupant(mid+n*0.12); oB=occupant(mid-n*0.12)
        if oA[0]=='cell' and oB[0]=='cell':
            adj[oA[1]].add(oB[1]); adj[oB[1]].add(oA[1])
    # BFS from public corridor cells
    start=[n for n,c in CELLS.items() if c['unit'] is None]
    seen=set(start); stack=list(start)
    while stack:
        x=stack.pop()
        for y in adj[x]:
            if y not in seen: seen.add(y);stack.append(y)
    unreachable=[n for n in CELLS if n not in seen]
    return unreachable, adj

if __name__=='__main__':
    layout=build()
    comps,res=simulate(layout)
    tot={}
    print('components:',len(comps))
    for lab,area in res:
        u=lab.get('unit','pub')
        print(f"{str(u):>4} {lab['type']:<9} {str(area if area is None else round(area,2)):>7}")
        if area is not None and u!='pub': tot[u]=tot.get(u,0)+area
    print('--- totals ---')
    for u,a in sorted(tot.items()):
        tg=DATA['programme'][u]['net_area']
        print(f'unit {u}: {a:.2f} target {tg} diff {a-tg:+.2f}')
    unl=[c for c in comps if not any(c.contains(Point(l['at'])) for l in layout['labels'])]
    print('unlabeled:',[round(c.area,2) for c in unl])
    unreach,adj=connectivity(layout)
    print('unreachable cells:',unreach)
    json.dump(layout,open('/home/agent/work/layout.json','w'))
    print('walls:',len(layout['walls']),'labels:',len(layout['labels']),'doors:',len(layout['doors']))
