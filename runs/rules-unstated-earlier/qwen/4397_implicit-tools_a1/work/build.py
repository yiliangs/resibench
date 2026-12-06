import json, math
from shapely.geometry import Polygon, LineString, Point, box, MultiPolygon
from shapely.ops import unary_union, polygonize, linemerge
from shapely import affinity
from geo import ROUT, RCORES, fwd, inv, INPUT

FAC = 0.3
# parameters (rotated frame)
P = dict(
    south_split=9.2,      # U2/U3 demising
    cs_y=9.96,            # C_S south edge (stair1 south edge y=11.46)
    m1=20.9,              # U0/U1 boundary
    m2=30.1,              # U1/U5 boundary
    l2_y=35.11,           # L2 landing south edge (stair2 south y=36.31)
    n_split=7.8,          # U6/U4 demising
    u6_liv=49.0,          # U6 living south edge
    u4_liv=48.6,          # U4 living south edge
)

def R(x0,y0,x1,y1): return box(x0,y0,x1,y1)

spaces = []  # (unit, type, poly)
def add(unit, typ, *rects):
    p = unary_union([R(*r) for r in rects])
    spaces.append(dict(unit=unit, type=typ, poly=p))

def build(P):
    spaces.clear()
    ss=P['south_split']; cs=P['cs_y']; m1=P['m1']; m2=P['m2']; l2=P['l2_y']; ns=P['n_split']
    # ---- public corridors ----
    add(None,'corridor', (4.35,cs,11.63,11.46))                 # C_S
    add(None,'corridor', (0.25,l2,13.06,36.31))                 # L2
    add(None,'corridor', (6.13,36.31,13.06,38.83))              # C_N
    # ---- U2 (65) south-west ----
    add(2,'living',   (-0.4,2.71,4.5,6.8))
    add(2,'bedroom',  (-0.4,6.8,4.5,cs))
    add(2,'bedroom',  (4.5,6.8,7.6,cs))
    add(2,'kitchen',  (4.5,2.71,7.6,5.6))
    add(2,'bathroom', (7.6,2.71,ss,5.6))
    add(2,'corridor', (7.6,5.6,ss,cs),(4.5,5.6,7.6,6.8))
    add(2,'storeroom',(-0.4,cs,4.35,11.46))
    # ---- U3 (53) south-east ----
    add(3,'kitchen',  (ss,2.71,11.63,5.3))
    add(3,'bathroom', (ss,5.3,11.63,7.6))
    add(3,'corridor', (ss,7.6,11.63,cs),(11.63,7.6,12.9,11.46))
    add(3,'bedroom',  (12.9,7.6,16.4,11.46))
    add(3,'living',   (11.63,2.71,16.4,7.6))
    # ---- U0 (101) middle lower + W1 + E1 ----
    add(0,'bedroom',  (-0.4,11.46,4.35,14.16))                  # W1
    add(0,'bedroom',  (11.63,11.46,16.4,14.16))                 # E1
    add(0,'living',   (-0.4,14.16,6.2,m1))
    add(0,'kitchen',  (8.2,14.16,16.4,17.4))
    add(0,'bedroom',  (10.9,17.4,16.4,m1))
    add(0,'bathroom', (6.2,14.16,8.2,16.8))
    add(0,'storeroom',(6.2,16.8,8.2,18.9))
    add(0,'corridor', (6.2,18.9,10.9,m1),(8.2,16.8,10.9,18.9))
    # ---- U1 (101) middle band + entry strip ----
    add(1,'corridor', (0.25,25.2,13.06,26.2))                   # spine
    add(1,'corridor', (0.25,m2,1.55,l2))                        # entry strip
    add(1,'living',   (0.25,26.2,5.0,m2))
    add(1,'bedroom',  (0.25,m1,5.0,25.2))
    add(1,'bedroom',  (8.3,26.2,13.06,m2))
    add(1,'bedroom',  (8.3,m1,16.4,25.2))
    add(1,'kitchen',  (5.0,26.2,8.3,m2))
    add(1,'bathroom', (5.0,23.4,8.3,25.2))
    add(1,'storeroom',(5.0,m1,8.3,23.4))
    # ---- U5 (53) middle upper ----
    add(5,'corridor', (1.55,33.3,6.2,l2))
    add(5,'kitchen',  (1.55,m2,4.0,33.3))
    add(5,'storeroom',(4.0,m2,6.2,31.7))
    add(5,'bathroom', (4.0,31.7,6.2,33.3))
    add(5,'living',   (6.2,32.6,13.06,l2))
    add(5,'bedroom',  (6.2,m2,13.06,32.6))
    # ---- U6 (93) north-west ----
    add(6,'corridor', (3.9,38.83,ns,41.3),(3.9,41.3,4.9,P['u6_liv']))
    add(6,'kitchen',  (4.9,41.3,ns,44.3))
    add(6,'bathroom', (4.9,44.3,ns,46.6))
    add(6,'storeroom',(4.9,46.6,ns,P['u6_liv']))
    add(6,'bedroom',  (0.37,38.83,3.9,42.2))
    add(6,'bedroom',  (0.37,42.2,3.9,45.6))
    add(6,'bedroom',  (0.37,45.6,3.9,P['u6_liv']))
    add(6,'living',   (0.37,P['u6_liv'],ns,52.74))
    # ---- U4 (65) north-east ----
    add(4,'corridor', (ns,38.83,10.6,41.0),(ns,41.0,8.6,P['u4_liv']))
    add(4,'bathroom', (8.6,41.0,10.6,43.5))
    add(4,'kitchen',  (8.6,43.5,10.6,46.5))
    add(4,'storeroom',(8.6,46.5,10.6,P['u4_liv']))
    add(4,'bedroom',  (10.6,38.83,13.14,43.5))
    add(4,'bedroom',  (10.6,43.5,13.14,P['u4_liv']))
    add(4,'living',   (ns,P['u4_liv'],13.14,52.74))
    return spaces

# doors: (x, y, width, kind, 'H'/'V')  H = door in horizontal wall (opening along x)
def make_doors(P):
  return [
    (8.0,11.46,1.2,'room','H'),      # stair1 <-> C_S  (public-public -> room kind)
    (8.4,P['cs_y'],0.9,'entrance','H'),  # C_S <-> U2
    (10.4,P['cs_y'],0.9,'entrance','H'), # C_S <-> U3
    (5.2,14.16,0.9,'entrance','H'),  # stair1 <-> U0 living
    (2.5,6.8,0.8,'room','H'),
    (7.6,8.4,0.8,'room','V'),
    (6.0,5.6,0.8,'room','H'),
    (8.4,5.6,0.8,'room','H'),
    (4.5,6.2,0.8,'room','V'),
    (2.0,P['cs_y'],0.8,'room','H'),
    (12.2,7.6,0.8,'room','H'),
    (12.9,9.0,0.8,'room','V'),
    (10.4,7.6,0.8,'room','H'),
    (11.63,4.2,0.8,'room','V'),
    (6.2,19.8,0.8,'room','V'),
    (9.5,17.4,0.8,'room','H'),
    (10.9,19.8,0.8,'room','V'),
    (7.2,16.8,0.8,'room','H'),
    (7.2,18.9,0.8,'room','H'),
    (2.5,14.16,0.8,'room','H'),
    (13.0,14.16,0.8,'room','H'),
    (1.0,P['l2_y'],0.9,'entrance','H'),  # L2 <-> U1
    (1.0,P['m2'],0.9,'room','H'),
    (2.5,26.2,0.8,'room','H'),
    (2.5,25.2,0.8,'room','H'),
    (10.5,26.2,0.8,'room','H'),
    (10.5,25.2,0.8,'room','H'),
    (6.5,26.2,0.8,'room','H'),
    (6.5,25.2,0.8,'room','H'),
    (8.3,22.0,0.8,'room','V'),
    (4.0,P['l2_y'],0.9,'entrance','H'),  # L2 <-> U5
    (2.8,33.3,0.8,'room','H'),
    (5.1,33.3,0.8,'room','H'),
    (6.2,34.2,0.8,'room','V'),
    (9.5,32.6,0.8,'room','H'),
    (4.0,30.9,0.8,'room','V'),
    (3.0,36.31,1.2,'room','H'),      # stair2 <-> L2
    (6.13,37.5,1.2,'room','V'),      # stair2 <-> C_N
    (9.5,36.31,1.5,'room','H'),      # L2 <-> C_N open
    (5.5,38.83,0.9,'entrance','H'),  # stair2 <-> U6
    (9.0,38.83,0.9,'entrance','H'),  # C_N <-> U4
    (3.9,40.0,0.8,'room','V'),
    (4.9,42.8,0.8,'room','V'),
    (4.9,45.5,0.8,'room','V'),
    (4.9,47.8,0.8,'room','V'),
    (3.9,43.9,0.8,'room','V'),
    (3.9,47.3,0.8,'room','V'),
    (4.4,P['u6_liv'],0.8,'room','H'),
    (10.6,40.0,0.8,'room','V'),
    (8.6,42.2,0.8,'room','V'),
    (8.6,45.0,0.8,'room','V'),
    (8.6,47.2,0.8,'room','V'),
    (8.1,P['u4_liv'],0.8,'room','H'),
    (11.7,P['u4_liv'],0.8,'room','H'),
]

OPEN_PAIRS = set()  # (idA,idB) zero-thickness

def edge_segments(poly):
    segs=[]
    rings=[poly.exterior]+list(poly.interiors)
    for ring in rings:
        cs=list(ring.coords)
        for a,b in zip(cs[:-1],cs[1:]):
            if abs(a[0]-b[0])<1e-9 or abs(a[1]-b[1])<1e-9:
                segs.append((a,b))
            else:
                # split non-axis aligned into steps (shouldn't happen)
                segs.append((a,b))
    return segs

def neighbor(pt, exclude):
    for i,s in enumerate(spaces):
        if i==exclude: continue
        if s['poly'].covers(Point(pt)): return i
    return None

def gen_walls():
    walls=[]  # (p0,p1,thickness)
    # gather breakpoints per line from all space vertices
    verts=[]
    for s in spaces:
        for ring in [s['poly'].exterior]+list(s['poly'].interiors):
            verts.extend(list(ring.coords))
    from shapely.prepared import prep
    preps=[prep(s['poly']) for s in spaces]
    def nb(pt, excl):
        P=Point(pt)
        for j,pr in enumerate(preps):
            if j==excl: continue
            if pr.covers(P): return j
        return None
    for i,s in enumerate(spaces):
        for a,b in edge_segments(s['poly']):
            horiz=abs(a[1]-b[1])<1e-6
            if horiz:
                c=a[1]; lo,hi=sorted([a[0],b[0]])
                bps={lo,hi}
                for vx,vy in verts:
                    if abs(vy-c)<1e-6 and lo<vx<hi: bps.add(vx)
                bps=sorted(bps)
                for s0,s1 in zip(bps[:-1],bps[1:]):
                    if s1-s0<1e-6: continue
                    mx=(s0+s1)/2
                    n1=nb((mx,c+0.03),i); n2=nb((mx,c-0.03),i)
                    j=n1 if n1 is not None else n2
                    if j is None or j<i: continue
                    t=0.1 if (s['unit']==spaces[j]['unit'] and s['unit'] is not None) else 0.15
                    if (i,j) in OPEN_PAIRS or (j,i) in OPEN_PAIRS: t=0.0
                    walls.append(((s0,c),(s1,c),t))
            else:
                c=a[0]; lo,hi=sorted([a[1],b[1]])
                bps={lo,hi}
                for vx,vy in verts:
                    if abs(vx-c)<1e-6 and lo<vy<hi: bps.add(vy)
                bps=sorted(bps)
                for s0,s1 in zip(bps[:-1],bps[1:]):
                    if s1-s0<1e-6: continue
                    my=(s0+s1)/2
                    n1=nb((c+0.03,my),i); n2=nb((c-0.03,my),i)
                    j=n1 if n1 is not None else n2
                    if j is None or j<i: continue
                    t=0.1 if (s['unit']==spaces[j]['unit'] and s['unit'] is not None) else 0.15
                    if (i,j) in OPEN_PAIRS or (j,i) in OPEN_PAIRS: t=0.0
                    walls.append(((c,s0),(c,s1),t))
    # core ring walls
    for t,p in RCORES:
        th=0.15 if t=='staircase' else 0.1
        for ring in [p.exterior]+list(p.interiors):
            cs=list(ring.coords)
            for a,b in zip(cs[:-1],cs[1:]):
                walls.append((a,b,th))
    return walls

def merge_walls(walls):
    # group by thickness & orientation & line coord, merge overlaps
    from collections import defaultdict
    groups=defaultdict(list)
    for a,b,t in walls:
        if t==0:
            groups[('zero',a,b)].append((a,b)); continue
        if abs(a[1]-b[1])<1e-6:
            groups[('H',round(a[1],4),t)].append((min(a[0],b[0]),max(a[0],b[0])))
        elif abs(a[0]-b[0])<1e-6:
            groups[('V',round(a[0],4),t)].append((min(a[1],b[1]),max(a[1],b[1])))
        else:
            groups[('D',a,b,t)].append((a,b))
    out=[]
    for k,segs in groups.items():
        if k[0]=='H':
            _,y,t=k; iv=sorted(segs); merged=[]
            for s,e in iv:
                if merged and s<=merged[-1][1]+1e-6: merged[-1]=(merged[-1][0],max(merged[-1][1],e))
                else: merged.append((s,e))
            for s,e in merged: out.append(((s,y),(e,y),t))
        elif k[0]=='V':
            _,x,t=k; iv=sorted(segs); merged=[]
            for s,e in iv:
                if merged and s<=merged[-1][1]+1e-6: merged[-1]=(merged[-1][0],max(merged[-1][1],e))
                else: merged.append((s,e))
            for s,e in merged: out.append(((x,s),(x,e),t))
        else:
            for a,b in segs: out.append((a,b,k[-1] if k[0]=='D' else 0.0))
    return out

def wall_band(a,b,t):
    if t==0: return None
    return LineString([a,b]).buffer(t/2, cap_style=1, join_style=1)

def door_rect(x,y,w,orient,t=0.3):
    if orient=='H': return box(x-w/2,y-t/2,x+w/2,y+t/2)
    return box(x-t/2,y-w/2,x+t/2,y+w/2)

def simulate(walls, doors, verbose=True):
    inner=ROUT.buffer(-FAC)
    bands=[wall_band(a,b,t) for a,b,t in walls if t>0]
    coresolid=unary_union([Polygon(p.exterior) for _,p in RCORES])
    solid=unary_union([coresolid]+[b for b in bands if b])
    gaps=unary_union([door_rect(x,y,w,o) for x,y,w,k,o in doors])
    solid_d=solid.difference(gaps)
    free=inner.difference(solid)          # areas: walls solid, doors ignored
    polys=list(free.geoms) if isinstance(free,MultiPolygon) else [free]
    results=[]
    used={}
    for s in spaces:
        best=None; ba=0
        for k,p in enumerate(polys):
            a=s['poly'].intersection(p).area
            if a>ba: ba=a; best=k
        if best is None or ba<0.5*s['poly'].area:
            results.append((s,None,0)); continue
        used.setdefault(best,[]).append(s['type'])
        results.append((s,polys[best],polys[best].area))
    dup={k:v for k,v in used.items() if len(v)>1}
    if dup: print('*** DUPLICATE COMPONENTS (missing walls):', dup)
    return results, polys, solid_d

def report(P):
    build(P)
    walls=merge_walls(gen_walls())
    doors=make_doors(P)
    res,polys,solid=simulate(walls,doors)
    tot={}
    print('--- rooms ---')
    for s,rp,area in res:
        u=s['unit']; key=u if u is not None else 'pub'
        tot[key]=tot.get(key,0)+area
        flag='' if rp is not None else '  *** NO ROOM ***'
        print(f"u{u} {s['type']:9s} {area:6.2f}{flag}")
    print('--- unit totals ---')
    targets={0:101,1:101,2:65,3:53,4:65,5:53,6:93}
    for u in range(7):
        print(f"unit {u}: {tot.get(u,0):6.2f}  target {targets[u]}  diff {tot.get(u,0)-targets[u]:+.2f}")
    print('public corridor:', round(tot.get('pub',0),2))
    covered=unary_union([rp for s,rp,a in res if rp])
    inner=ROUT.buffer(-FAC)
    unused=inner.difference(covered).difference(unary_union([Polygon(p.exterior) for _,p in RCORES]))
    print('unused area:', round(unused.area,2))
    return res, walls, doors

if __name__=='__main__':
    report(P)
