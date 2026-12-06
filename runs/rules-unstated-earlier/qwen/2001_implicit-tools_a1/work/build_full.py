import json
from shapely.geometry import Point, Polygon
from geom import to_xy, to_st, programme
from check import build
from design import W as MAJOR

# internal walls (st)
INT = [
    # ---- unit 1 (south) ----
    ([[6.2,1.5],[6.2,10.5]], 0.12),
    ([[-2,6.8],[6.2,6.8]], 0.12),
    ([[6.2,7.0],[17,7.0]], 0.12),
    ([[8.6,5.5],[8.6,12.8]], 0.12),
    ([[8.6,10.0],[17,10.0]], 0.12),
    ([[10.8,10.0],[10.8,12.8]], 0.12),
    ([[6.2,5.5],[8.6,5.5]], 0.0),     # kitchen open to living
    # shaft D enclosure
    ([[8.85,6.4],[9.3,6.4]], 0.5),
    # ---- unit 0 (west strip) ----
    ([[-2,17.8],[6.81,17.8]], 0.12),   # bedroom / lower
    ([[-2,15.8],[6.81,15.8]], 0.12),   # hall+bath / living
    ([[4.45,15.8],[4.45,17.8]], 0.12),  # bath / hall
    ([[-2,12.6],[6.81,12.6]], 0.0),    # kitchen open to living
    # ---- unit 2 (north) ----
    ([[6.81,19.6],[17,19.6]], 0.12),    # hall+kitchen / living
    ([[9.5,18.1],[9.5,19.6]], 0.12),    # hall / kitchen
    ([[6.81,23.0],[17,23.0]], 0.12),    # living / north rooms
    ([[9.7,23.0],[9.7,28]], 0.12),      # bath+store / bedroom1
    ([[6.81,24.5],[9.7,24.5]], 0.12),   # store / bath
    ([[6.81,21.0],[6.81,28]], 0.12),    # bedroom2 east wall
    ([[1.95,21.0],[1.95,25.4]], 0.12),  # west bulge2 balcony wall
    # shaft A enclosure
    ([[5.9,19.72],[8.15,19.72]], 0.3),
    # shaft C enclosure
    ([[8.9,23.21],[9.35,23.21]], 0.5),
]

WALLS = MAJOR + INT

# labels in st: (s,t,type,unit)  unit None = public corridor
LABELS = [
    # unit1
    (4.0,8.8,'bedroom',1),
    (4.0,4.5,'bedroom',1),
    (11.0,8.5,'bedroom',1),
    (9.7,11.5,'bathroom',1),
    (12.3,11.5,'dining',1),
    (10.0,4.0,'living',1),
    (7.4,6.2,'kitchen',1),
    (7.4,9.5,'corridor',1),
    # unit0
    (4.4,19.8,'bedroom',0),
    (3.2,16.8,'bathroom',0),
    (5.6,16.8,'corridor',0),
    (4.4,14.2,'living',0),
    (4.4,11.6,'kitchen',0),
    # unit2
    (8.0,18.7,'corridor',2),
    (11.5,18.7,'kitchen',2),
    (10.0,21.3,'living',2),
    (11.5,25.0,'bedroom',2),
    (4.4,24.0,'bedroom',2),
    (8.0,23.7,'storeroom',2),
    (8.0,25.6,'bathroom',2),
    (0.6,23.5,'balcony',2),
    # public corridor
    (7.6,12.5,'corridor',None),
]

# doors in st: (s,t,width,kind)
DOORS = [
    # entrances
    (7.4,10.5,0.9,'entrance'),   # unit1 hall -> corridor
    (6.81,16.8,0.9,'entrance'),  # unit0 hall -> corridor
    (8.0,18.1,0.9,'entrance'),   # unit2 hall -> landing
    # unit1 room doors
    (7.4,7.0,0.8,'room'),        # hall-kitchen
    (6.2,8.5,0.8,'room'),        # hall-bed1
    (8.6,8.5,0.8,'room'),        # hall-bed3
    (9.7,10.0,0.8,'room'),       # bed3-bath
    (10.8,11.4,0.8,'room'),      # bath-dining
    (6.2,4.5,0.8,'room'),        # living-bed2
    # unit0 room doors
    (4.45,16.8,0.8,'room'),      # hall-bath
    (5.6,15.8,0.8,'room'),       # hall-living
    (5.6,17.8,0.8,'room'),       # hall-bedroom
    # unit2 room doors
    (9.5,18.8,0.8,'room'),       # hall-kitchen
    (8.0,19.6,0.8,'room'),       # hall-living
    (6.81,24.0,0.8,'room'),      # living-bedroom2
    (11.5,23.0,0.8,'room'),      # living-bedroom1
    (8.0,23.0,0.8,'room'),       # living-storeroom
    (8.0,24.5,0.8,'room'),       # storeroom-bath
    (1.95,23.5,0.8,'room'),      # bedroom2-balcony
]

def run(write=False):
    cells, free, I = build(WALLS, 0.2)
    # match labels
    used = {}
    net = {0:0.0,1:0.0,2:0.0}
    gross = {0:0.0,1:0.0,2:0.0}
    unmatched=[]
    for (s,t,typ,unit) in LABELS:
        x,y = to_xy(s,t)
        p = Point(x,y)
        found=None
        for i,c in enumerate(cells):
            if c.contains(p):
                found=i; break
        if found is None:
            unmatched.append((s,t,typ,unit)); continue
        if found in used:
            print("DUP label cell", found, used[found], (s,t,typ,unit))
        used[found]=(typ,unit)
        if unit is not None:
            gross[unit]+=c.area
            if typ!='balcony':
                net[unit]+=c.area
    print("unmatched labels:", unmatched)
    unl=[(round(to_st(c.representative_point().x,c.representative_point().y)[1],2),
          round(to_st(c.representative_point().x,c.representative_point().y)[0],2),
          round(c.area,2)) for i,c in enumerate(cells) if i not in used]
    print("unlabeled cells (t,s,area):", sorted(unl))
    for u in (0,1,2):
        tgt = programme[u]['net_area']
        print(f"unit{u}: net={net[u]:.2f} gross={gross[u]:.2f} target={tgt} diff={net[u]-tgt:+.2f}")
    print("n cells", len(cells), "labeled", len(used))
    return cells, used

def verify_connectivity():
    from geom import interior, CORES
    from shapely.geometry import LineString, box as sbox
    from shapely.ops import unary_union
    I = interior(0.2)
    regs=[]
    for path,th in WALLS:
        if th>0:
            regs.append(LineString([to_xy(*p) for p in path]).buffer(th/2,cap_style=2,join_style=2))
    wallreg = unary_union(regs)
    # open doors
    for (s,t,w,kind) in DOORS:
        b = sbox(s-w/2-0.05, t-w/2-0.05, s+w/2+0.05, t+w/2+0.05)
        bp = Polygon([to_xy(x,y) for x,y in b.exterior.coords])
        wallreg = wallreg.difference(bp)
    free = I.difference(wallreg)
    for c in CORES: free = free.difference(c)
    comps = [g for g in (free.geoms if free.geom_type=='MultiPolygon' else [free]) if g.area>0.05]
    # assign labels
    lab_comp={}
    for (s,t,typ,unit) in LABELS:
        x,y=to_xy(s,t); p=Point(x,y)
        for i,c in enumerate(comps):
            if c.contains(p): lab_comp[(s,t,typ,unit)]=i; break
    from collections import defaultdict
    byunit=defaultdict(set)
    for (s,t,typ,unit),i in lab_comp.items():
        byunit[unit].add(i)
    print("components:", len(comps))
    for u in (0,1,2,None):
        print("unit",u,"components",byunit[u])
    return comps, lab_comp

def emit():
    from geom import OUT
    from shapely.geometry import LineString, MultiLineString
    walls=[]
    for path,th in WALLS:
        xy=[to_xy(s,t) for s,t in path]
        ls=LineString(xy)
        clipped=ls.intersection(OUT)
        segs=[]
        if clipped.geom_type=='LineString': segs=[clipped]
        elif clipped.geom_type in ('MultiLineString','GeometryCollection'):
            segs=[g for g in clipped.geoms if g.geom_type=='LineString' and g.length>0.01]
        if segs:
            seg=max(segs,key=lambda g:g.length)
            xy=[(p[0],p[1]) for p in seg.coords]
        walls.append({"path":[[round(x,2),round(y,2)] for x,y in xy],"thickness":th})
    labels=[]
    for (s,t,typ,unit) in LABELS:
        x,y=to_xy(s,t)
        d={"at":[round(x,2),round(y,2)],"type":typ}
        if unit is not None: d["unit"]=unit
        labels.append(d)
    doors=[{"at":[round(to_xy(s,t)[0],2),round(to_xy(s,t)[1],2)],"width":w,"kind":k} for (s,t,w,k) in DOORS]
    obj={"facade":0.2,"walls":walls,"labels":labels,"doors":doors}
    json.dump(obj, open('/home/agent/work/layout.json','w'))
    print("wrote layout.json", len(walls),"walls",len(labels),"labels",len(doors),"doors")

if __name__=="__main__":
    run()
    verify_connectivity()
    emit()
