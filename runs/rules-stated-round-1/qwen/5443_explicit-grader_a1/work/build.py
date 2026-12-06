import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
import shapely

S13 = math.sqrt(13.0)
def to_uv(p):
    x, y = p
    return ((3*x - 2*y)/S13, (2*x + 3*y)/S13)
def to_xy(p):
    u, v = p
    return ((3*u + 2*v)/S13, (-2*u + 3*v)/S13)
def r2(p):
    return [round(p[0], 2), round(p[1], 2)]

inp = json.load(open('input.json'))
OUT = Polygon(inp['outline'])
CORES = [Polygon(c['polygon']) for c in inp['cores']]
FAC = 0.25

W = []
def wall(pts, t=0.2):
    W.append((pts, t))
def iw(pts, t=0.12):
    wall(pts, t)

# ================= demising / corridor walls =================
wall([[-16.96,31.20],[-8.62,31.20]])                      # T0|B0
wall([[-8.62,30.74],[-8.62,35.86]])                       # T0|stair1, B0|stair1
wall([[-8.62,30.74],[-7.63,30.74],[-7.63,31.11],[-6.06,31.11]])  # B0|stair1
wall([[-6.06,25.70],[-6.06,35.86]])                       # B0|B1, stair1|T1/B1
wall([[-6.06,31.30],[10.43,31.30]])                       # T1|corrL
wall([[10.43,31.30],[10.43,35.86]])                       # T1|stair2
wall([[-3.2,29.80],[-3.2,31.30]])                         # corrL left end
wall([[-6.06,31.30],[-3.2,31.30]])                        # B1 notch|T1
wall([[-3.2,29.80],[21.4,29.80]])                         # corrL bottom
wall([[12.82,31.30],[12.82,35.86]])                       # T2|stair2
wall([[12.82,31.30],[21.4,31.30]])                        # T2|corrL
wall([[21.4,29.80],[21.4,31.09]])                         # corrL end|B3
wall([[21.4,31.09],[31.91,31.09]])                        # corrR bottom
wall([[21.4,32.59],[30.89,32.59]])                        # T2|corrR + sliver wall
wall([[21.4,31.09],[21.4,32.59]])                         # corrR left end
wall([[29.52,32.59],[29.52,37.63]])                       # T2|stair3
wall([[29.52,27.60],[29.52,31.09]])                       # B3|B5
wall([[31.93,31.09],[31.93,33.30]])                       # corrR end|B5, stair3|B5
wall([[31.93,33.30],[31.93,37.63]])                       # TR|stair3
wall([[31.93,33.30],[40.35,33.30]])                       # TR|B5
wall([[4.6,24.60],[4.6,29.90]])                           # B1|B2
wall([[17.2,24.60],[17.2,29.80]])                         # B2|B3

# ================= T0 unit0 (1.5R) =================
iw([[-11.6,31.20],[-11.6,36.90]],0.18)   # living|hall
iw([[-12.8,31.20],[-12.8,36.90]],0.18)   # hall|kitchen/bath
iw([[-16.96,33.40],[-12.8,33.40]],0.18)  # kitchen|bath
# ================= TR unit6 (1.5R) =================
iw([[35.0,33.30],[35.0,38.60]])
iw([[36.2,33.30],[36.2,38.60]])
iw([[36.2,35.30],[40.35,35.30]])
# ================= T1 unit1 (3.5R) =================
iw([[-6.06,32.90],[5.4,32.90]])     # top row | hall/bath
iw([[5.4,31.30],[5.4,36.90]])       # living | rest
iw([[-2.56,32.90],[-2.56,36.90]])   # kitchen|bed1
iw([[1.4,32.90],[1.4,36.90]])     # bed1|bed2
iw([[-4.6,31.30],[-4.6,32.90]])   # bath|hall
# ================= T2 unit8 (3.5R) =================
iw([[12.82,33.00],[21.4,33.00]],0.18)    # L top row | hall
iw([[21.4,34.48],[29.52,34.48]],0.18)    # R top row (living) | hall/kitchen/bath
iw([[16.9,33.00],[16.9,36.90]],0.18)     # bed1|bed2
iw([[21.4,33.00],[21.4,37.60]],0.18)     # bed2|hallR/living
iw([[24.3,32.59],[24.3,34.48]],0.18)     # hallR|kitchen
iw([[26.9,32.59],[26.9,34.48]],0.18)     # kitchen|bath
# ================= B0 unit2 (2.5R) =================
iw([[-16.96,28.60],[-6.06,28.60]])  # bottom row | top row
iw([[-9.6,24.60],[-9.6,28.60]])     # living|bed
iw([[-13.9,28.60],[-13.9,31.20]])   # kitchen|hall
iw([[-8.0,28.60],[-8.0,30.00]])     # hall|bath
iw([[-8.0,30.00],[-6.06,30.00]])    # bath|hall notch
# ================= B1 unit3 (2.5R) =================
iw([[-6.06,28.20],[4.6,28.20]])     # bottom row | top row
iw([[-1.0,24.60],[-1.0,28.20]])     # bed|living
iw([[0.5,28.20],[0.5,29.80]])       # hall|bath
iw([[2.0,28.20],[2.0,29.80]])       # bath|kitchen
# ================= B2 unit4 (2.5R) =================
iw([[4.6,27.90],[14.0,27.90]])      # bottom row | top row
iw([[14.0,24.60],[14.0,29.80]])     # living/bath | bed
iw([[9.5,27.90],[9.5,29.80]])       # hall|kitchen
iw([[9.0,24.60],[9.0,27.90]])       # dining|living
iw([[12.1,27.90],[12.1,29.80]])     # kitchen|bath
# ================= B3 unit7 (2.5R) =================
iw([[21.4,25.70],[21.4,29.40]])     # bed | living R (door at 27.3)
iw([[21.4,29.40],[21.4,29.80]])     # living L-top | hall R
iw([[21.4,29.40],[27.6,29.40]])     # living R | top row
iw([[26.8,26.50],[26.8,29.40]])     # living R | store
iw([[23.0,29.40],[23.0,31.09]])     # hall|kitchen
iw([[25.6,29.40],[25.6,31.09]])     # kitchen|bath
iw([[27.6,29.40],[27.6,31.09]])     # bath|store
# ================= B5 unit5 (2.5R) =================
iw([[29.52,30.00],[40.35,30.00]])   # bottom row | top row
iw([[33.8,27.60],[33.8,30.00]])     # bed|living
iw([[36.2,30.00],[36.2,33.30]])     # hall|kitchen
iw([[38.5,30.00],[38.5,33.30]])     # kitchen|bath

# ================= labels =================
L = []
def lab(u, v, t, unit=None):
    L.append((u, v, t, unit))
lab(-10.1,33.4,'living',0); lab(-12.2,33.4,'corridor',0); lab(-14.8,34.5,'kitchen',0); lab(-14.8,32.3,'bathroom',0)
lab(33.4,35.3,'living',6); lab(35.6,35.3,'corridor',6); lab(38.1,36.3,'kitchen',6); lab(38.1,34.3,'bathroom',6)
lab(-4.3,34.3,'kitchen',1); lab(-0.5,34.3,'bedroom',1); lab(3.4,34.3,'bedroom',1); lab(7.9,33.4,'living',1)
lab(-5.4,32.2,'bathroom',1); lab(0.3,32.2,'corridor',1)
lab(14.8,34.3,'bedroom',8); lab(19.1,34.3,'bedroom',8); lab(25.4,35.9,'living',8)
lab(17.0,32.1,'corridor',8); lab(25.6,33.5,'kitchen',8); lab(28.2,33.5,'bathroom',8)
lab(-13.2,26.7,'living',2); lab(-7.8,26.7,'bedroom',2); lab(-15.3,29.9,'kitchen',2); lab(-11.0,29.9,'corridor',2); lab(-7.0,29.3,'bathroom',2)
lab(1.8,26.4,'living',3); lab(-3.5,26.4,'bedroom',3); lab(-4.3,29.6,'corridor',3); lab(1.25,29.00,'bathroom',3); lab(3.5,29.00,'kitchen',3)
lab(7.0,26.4,'dining',4); lab(11.5,26.4,'living',4); lab(15.7,27.0,'bedroom',4); lab(7.0,28.9,'corridor',4); lab(10.8,28.9,'kitchen',4); lab(13.0,28.9,'bathroom',4)
lab(19.4,26.9,'bedroom',7); lab(23.5,28.2,'living',7)
lab(22.2,30.4,'corridor',7); lab(24.3,30.4,'kitchen',7); lab(26.6,30.4,'bathroom',7); lab(28.5,30.4,'storeroom',7)
lab(31.6,28.4,'bedroom',5); lab(37.5,28.4,'living',5); lab(32.5,30.7,'corridor',5); lab(37.5,31.6,'kitchen',5); lab(39.3,31.6,'bathroom',5)
lab(10.0,30.6,'corridor',None)
lab(26.0,31.95,'corridor',None)

# ================= doors =================
D = []
def door(u, v, w, k):
    D.append((u, v, w, k))
door(-8.62,33.4,1.0,'entrance')   # 0 -> living
door(8.0,31.30,1.0,'entrance')    # 1 -> living
door(-6.8,31.11,1.0,'entrance')   # 2 -> hall notch
door(-2.2,29.80,1.0,'entrance')   # 3 -> hall
door(6.0,29.80,1.0,'entrance')    # 4 -> hall
door(30.5,31.09,1.0,'entrance')   # 5 -> hall
door(31.93,34.5,1.0,'entrance')   # 6 -> living
door(22.2,31.09,1.0,'entrance')   # 7 -> hall
door(13.6,31.30,1.0,'entrance')   # 8 -> hall
door(-11.6,33.4,0.85,'room')      # 0 hall-living
door(-12.8,34.5,0.85,'room')      # 0 hall-kitchen
door(-12.8,32.3,0.85,'room')      # 0 hall-bath
door(35.0,35.3,0.85,'room')       # 6 living-hall
door(36.2,36.3,0.85,'room')       # 6 hall-kitchen
door(36.2,34.3,0.85,'room')       # 6 hall-bath
door(-4.16,32.90,0.85,'room')     # 1 hall-kitchen
door(-0.5,32.90,0.85,'room')      # 1 hall-bed1
door(3.4,32.90,0.85,'room')       # 1 hall-bed2
door(5.4,32.2,0.85,'room')        # 1 hall-living
door(-4.6,32.2,0.85,'room')      # 1 hall-bath
door(14.8,33.00,0.85,'room')      # 8 hall-bed1
door(19.1,33.00,0.85,'room')      # 8 hall-bed2
door(22.8,34.48,0.85,'room')      # 8 hall-living
door(24.3,33.5,0.85,'room')       # 8 hall-kitchen
door(28.2,34.48,0.85,'room')      # 8 living-bath
door(-11.0,28.60,0.85,'room')     # 2 hall-living
door(-8.8,28.60,0.85,'room')      # 2 hall-bed
door(-13.9,29.9,0.85,'room')      # 2 hall-kitchen
door(-8.0,29.3,0.85,'room')       # 2 hall-bath
door(-0.2,28.20,0.85,'room')      # 3 hall-living
door(-3.5,28.20,0.85,'room')      # 3 hall-bed
door(0.5,29.00,0.85,'room')       # 3 hall-bath
door(3.5,28.20,0.85,'room')       # 3 living-kitchen
door(8.7,27.90,0.85,'room')       # 4 hall-dining
door(9.0,26.8,0.85,'room')        # 4 dining-living
door(9.5,28.9,0.85,'room')        # 4 hall-kitchen
door(13.0,27.90,0.85,'room')      # 4 living-bath
door(14.0,27.0,0.85,'room')       # 4 living-bed
door(21.4,27.3,0.85,'room')       # 7 bed-living
door(22.2,29.40,0.85,'room')      # 7 living-hall
door(23.0,30.4,0.85,'room')       # 7 hall-kitchen
door(26.2,29.40,0.85,'room')      # 7 living-bath
door(27.6,30.4,0.85,'room')       # 7 bath-store
door(31.5,30.00,0.85,'room')      # 5 hall-bed
door(35.6,30.00,0.85,'room')      # 5 hall-living
door(36.2,31.6,0.85,'room')       # 5 hall-kitchen
door(39.4,30.00,0.85,'room')      # 5 living-bath

def build():
    walls = [{"path":[r2(to_xy(p)) for p in pts], "thickness":t} for pts,t in W]
    labels = []
    for u,v,t,unit in L:
        d = {"at": r2(to_xy((u,v))), "type":t}
        if unit is not None: d["unit"]=unit
        labels.append(d)
    doors = [{"at": r2(to_xy((u,v))), "width":w, "kind":k} for u,v,w,k in D]
    return {"facade":FAC, "walls":walls, "labels":labels, "doors":doors}

def evaluate(verbose=True):
    interior = OUT.buffer(-FAC, join_style=2)
    bands = []
    for pts,t in W:
        if t>0:
            ls = LineString([to_xy(p) for p in pts])
            bands.append(ls.buffer(t/2, cap_style=2, join_style=2))
    wb = unary_union(bands)
    region = interior.difference(wb).difference(unary_union(CORES))
    polys = [g for g in region.geoms if g.geom_type=='Polygon'] if region.geom_type in ('MultiPolygon','GeometryCollection') else [region]
    spaces = []
    for p in polys:
        if p.area < 0.05: continue
        hit = None
        for u,v,t,unit in L:
            q = Point(to_xy((u,v)))
            if p.covers(q):
                hit = (t,unit); break
        spaces.append({'poly':p,'label':hit,'area':p.area})
    unlabeled = [s for s in spaces if s['label'] is None]
    if verbose:
        print("spaces:", len(spaces), " unlabeled:", len(unlabeled), " area:", round(sum(s['area'] for s in unlabeled),2))
        for s in unlabeled:
            c = s['poly'].centroid
            print("   unused uv", tuple(round(z,2) for z in to_uv((c.x,c.y))), "area", round(s['area'],2))
    nets = {}
    for s in spaces:
        if s['label'] and s['label'][1] is not None:
            nets.setdefault(s['label'][1], []).append((s['label'][0], s['area']))
    prog = {p['unit_index']:p for p in inp['programme']}
    ok = True
    for i in sorted(prog):
        rooms = nets.get(i, [])
        net = sum(a for t,a in rooms)
        tgt = prog[i]['net_area']
        nbed = sum(1 for t,a in rooms if t=='bedroom')
        nliv = sum(1 for t,a in rooms if t=='living')
        nkit = sum(1 for t,a in rooms if t=='kitchen')
        nbath = sum(1 for t,a in rooms if t=='bathroom')
        cnt = nbed+nliv+0.5*nkit
        flag = '' if abs(net-tgt)<=0.1*tgt and cnt==prog[i]['rooms'] and nbath>=1 and nkit>=1 and nliv>=1 else '  <<<< FAIL'
        if flag: ok=False
        if verbose:
            print(f"unit {i}: net {net:6.2f} tgt {tgt} [{0.9*tgt:.1f},{1.1*tgt:.1f}] rooms {cnt}{flag}")
            print("     " + "  ".join(f"{t}:{a:.1f}" for t,a in sorted(rooms)))
    corr = sum(s['area'] for s in spaces if s['label']==('corridor',None))
    if verbose: print("corridor area", round(corr,2), "limit", round(0.087*OUT.area,2))
    covered = sum(s['area'] for s in spaces if s['label']) + unary_union(CORES).area + wb.area + (OUT.area - interior.area)
    if verbose: print("coverage", round(covered/OUT.area*100,2), "%")
    def space_at(q):
        for idx,s in enumerate(spaces):
            if s['poly'].covers(q): return idx
        return None
    adj = {idx:set() for idx in range(len(spaces))}
    door_info = []
    for u,v,w,k in D:
        p = to_xy((u,v))
        best=None
        for pts,t in W:
            ls = LineString([to_xy(q) for q in pts])
            if ls.distance(Point(p)) < 0.06:
                pr = ls.project(Point(p))
                a = ls.interpolate(max(0,pr-0.05)); b = ls.interpolate(min(ls.length,pr+0.05))
                dx,dy = b.x-a.x, b.y-a.y
                n = math.hypot(dx,dy)
                if n==0: continue
                best=(t,-dy/n,dx/n); break
        if best is None:
            print("DOOR NOT ON WALL", r2(p), "uv", (u,v)); ok=False; continue
        t,nx,ny = best
        off = t/2+0.03
        s1 = space_at(Point(p[0]+nx*off, p[1]+ny*off))
        s2 = space_at(Point(p[0]-nx*off, p[1]-ny*off))
        if s1 is None or s2 is None:
            if not any(Point(p).distance(c)<0.3 for c in CORES):
                print("DOOR SIDE MISSING", (u,v), k, s1, s2); ok=False
        door_info.append((k,s1,s2,u,v))
        if s1 is not None and s2 is not None:
            adj[s1].add(s2); adj[s2].add(s1)
    for i in sorted(prog):
        idxs = [idx for idx,s in enumerate(spaces) if s['label'] and s['label'][1]==i]
        if not idxs: print("unit",i,"NO SPACES"); ok=False; continue
        seen={idxs[0]}; stack=[idxs[0]]
        while stack:
            x=stack.pop()
            for y in adj[x]:
                if y not in seen and spaces[y]['label'] and spaces[y]['label'][1]==i:
                    seen.add(y); stack.append(y)
        if len(seen)!=len(idxs):
            print("unit",i,"DISCONNECTED", len(seen), "/", len(idxs)); ok=False
        ent = [d for d in door_info if d[0]=='entrance' and any(s is not None and spaces[s]['label'] and spaces[s]['label'][1]==i for s in d[1:3])]
        if len(ent)!=1:
            print("unit",i,"entrances:",len(ent)); ok=False
        else:
            other = [s for s in ent[0][1:3] if s is not None and not (spaces[s]['label'] and spaces[s]['label'][1]==i)]
            for s in other:
                lb = spaces[s]['label']
                if lb != ('corridor',None):
                    # must be stair core adjacency: check door point near core
                    dd = Point(to_xy((ent[0][3],ent[0][4])))
                    if not any(dd.distance(c)<0.25 for c in CORES):
                        print("unit",i,"entrance onto non-corridor", lb); ok=False
    for idx,s in enumerate(spaces):
        if s['label']==('corridor',None):
            touch = [j for j,c in enumerate(CORES) if s['poly'].distance(c)<0.02]
            if verbose: print("corridor",idx,"area",round(s['area'],2),"touches stairs",touch)
            if not touch: print("CORRIDOR REACHES NO STAIR"); ok=False
    return ok

if __name__ == '__main__':
    out = build()
    json.dump(out, open('layout.json','w'))
    evaluate()
