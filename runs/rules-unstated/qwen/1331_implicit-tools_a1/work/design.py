import json, math
from shapely.geometry import Polygon, LineString, Point, MultiLineString
from shapely.ops import unary_union, polygonize
from shapely import affinity

TH = math.radians(44.0)
C, S = math.cos(TH), math.sin(TH)
OX, OY = 8.16, 0.0
def to_local(p):
    x, y = p[0]-OX, p[1]-OY
    return (x*C + y*S, -x*S + y*C)
def to_global(p):
    u, v = p
    return (round(OX + u*C - v*S, 2), round(OY + u*S + v*C, 2))

data = json.load(open('/home/agent/work/input.json'))
outline_l = Polygon([to_local(p) for p in data['outline']])
cores_l = [Polygon([to_local(p) for p in c['polygon']]) for c in data['cores']]
F = 0.3
inner = outline_l.buffer(-F)
facade_band = outline_l.difference(inner)

# walls: (path, thickness)
W = []
def w(pts, t=0.12): W.append((pts, t))

# ---- public corridor ----
w([(5.34,3.80),(16.26,3.80)])          # S wall
w([(5.34,5.41),(9.26,5.41)])           # N wall unit0 part
w([(12.07,5.41),(16.26,5.41)])         # N wall unit1 part + bath2 S
w([(5.34,3.80),(5.34,5.41)])           # W end
w([(16.26,3.80),(16.26,5.41)])         # E end
# ---- stair ring ----
w([(9.26,5.25),(9.26,11.55)],0.15)
w([(9.26,5.33),(12.07,5.33)],0.15)
w([(12.07,5.25),(12.07,10.99)],0.15)
w([(9.26,10.99),(12.07,10.99)],0.15)
# ---- demising south ----
w([(8.95,-1.8),(8.95,3.80)],0.2)
# ---- unit0 ----
w([(-0.5,3.80),(4.00,3.80)],0.0)       # kitchen|dining open
w([(4.00,-0.5),(4.00,3.80)],0.0)       # dining|living open
w([(4.00,3.80),(14.96,3.80)])          # living N / hall S (overlaps corridor S, fine)
w([(4.00,3.80),(4.00,7.60)])           # kitchen E
w([(0.29,7.60),(4.06,7.60)])           # bedroom1 S
w([(4.00,7.60),(4.00,11.55)])          # bedroom1 E
w([(4.00,8.96),(9.28,8.96)])           # bedroom2 S
w([(5.28,7.70),(9.28,7.70)])           # bath/store N (hall arm S)
w([(5.34,5.41),(5.34,7.70)])           # bath W (hall strip E)
w([(7.69,5.41),(7.69,7.70)])           # bath|store
# shaft2 ring
w([(6.28,8.62),(6.66,8.62),(6.66,8.97),(6.28,8.97),(6.28,8.62)])
# ---- unit1 ----
w([(12.07,7.70),(16.26,7.70)])         # bedroom3 S
w([(14.56,5.41),(14.56,7.70)])         # bath|bath2
w([(16.26,3.00),(16.26,10.97)])        # hall strip W
w([(17.46,3.00),(17.46,10.97)])        # hall strip E
w([(16.26,-1.6),(16.26,3.00)],0.0)     # living|kitchen open
w([(16.26,3.00),(20.93,3.00)])         # kitchen N / bedroomE S / hall S
w([(17.40,7.00),(20.93,7.00)])         # bedroomE|bedroomNE
# shaft3 ring
w([(14.49,7.69),(15.02,7.69),(15.02,8.05),(14.49,8.05),(14.49,7.69)])
# shaft1 & shaft4 rings (u12.03..12.24, v3.02..3.20 & 3.35..3.59) -> in unit1 living
w([(11.96,2.95),(12.31,2.95),(12.31,3.275),(11.96,3.275),(11.96,2.95)])
w([(11.96,3.275),(12.31,3.275),(12.31,3.66),(11.96,3.66),(11.96,3.275)])

labels = [
 ((2.1,2.0),'dining',0),
 ((6.3,1.5),'living',0),
 ((2.1,5.7),'kitchen',0),
 ((2.0,9.5),'bedroom',0),
 ((6.6,10.2),'bedroom',0),
 ((6.5,6.5),'bathroom',0),
 ((8.5,6.5),'storeroom',0),
 ((4.67,6.0),'corridor',0),
 ((10.0,4.6),'corridor',None),
 ((12.0,1.5),'living',1),
 ((18.4,1.2),'kitchen',1),
 ((13.5,9.3),'bedroom',1),
 ((13.3,6.5),'bathroom',1),
 ((15.4,6.5),'bathroom',1),
 ((19.0,5.0),'bedroom',1),
 ((19.0,9.0),'bedroom',1),
 ((16.86,7.0),'corridor',1),
]

doors = [
 ((5.34,4.60),1.0,'entrance'),
 ((16.26,4.60),1.0,'entrance'),
 ((10.6,5.33),1.1,'room'),
 ((4.00,8.3),0.8,'room'),
 ((5.9,8.96),0.8,'room'),
 ((6.5,7.70),0.8,'room'),
 ((8.5,7.70),0.7,'room'),
 ((4.67,3.80),0.9,'room'),
 ((4.00,6.5),0.8,'room'),
 ((16.26,9.0),0.8,'room'),
 ((13.3,7.70),0.8,'room'),
 ((16.26,6.5),0.8,'room'),
 ((17.46,5.0),0.8,'room'),
 ((17.46,8.5),0.8,'room'),
 ((16.86,3.00),0.8,'room'),
]

# build subdivision
lines = [outline_l.exterior, inner.exterior]
bands = []
for pts,t in W:
    ls = LineString(pts)
    if t>0:
        b = ls.buffer(t/2, cap_style=2, join_style=2)
        bands.append(b)
        lines.append(b.exterior)
    else:
        lines.append(ls)
for c in cores_l:
    lines.append(c.exterior)
merged = unary_union(lines)
polys = list(polygonize(merged))
core_u = unary_union(cores_l)
band_u = unary_union(bands) if bands else Polygon()

free = []
for p in polys:
    rp = p.representative_point()
    if facade_band.contains(rp): continue
    if band_u.contains(rp): continue
    if core_u.contains(rp): continue
    free.append(p)

def cell_at(pt):
    for p in free:
        if p.contains(Point(pt)): return p
    return None

tot = {}
used = 0
seen = set()
print("FREE CELLS:")
for pt,typ,unit in labels:
    c = cell_at(pt)
    if c is None:
        print("  NO CELL", pt, typ, unit); continue
    a = c.area
    dup = id(c) in seen
    seen.add(id(c))
    print(f"  {typ:10s} u{unit} at {pt}: {a:.2f}{' DUP' if dup else ''}")
    if not dup and unit is not None and typ!='balcony':
        tot[unit] = tot.get(unit,0)+a
    used += a
print("NET:", {k:round(v,2) for k,v in tot.items()}, "targets 94 / 102")
# unlabeled free cells
lab_cells = set()
for pt,typ,unit in labels:
    c = cell_at(pt)
    if c: lab_cells.add(id(c))
unl = [p for p in free if id(p) not in lab_cells]
print("UNLABELED free:", [(round(p.area,2), [round(x,2) for x in p.representative_point().coords[0]]) for p in unl])
covered = outline_l.area - sum(p.area for p in unl)
print(f"coverage {covered/outline_l.area*100:.2f}%  plate {outline_l.area:.2f}")

# ---------- build global output & verify ----------
outline_g = Polygon(data['outline'])
cores_g = [Polygon(c['polygon']) for c in data['cores']]
inner_g = outline_g.buffer(-F)
facade_g = outline_g.difference(inner_g)
walls_g = [{"path":[to_global(p) for p in pts],"thickness":t} for pts,t in W]
labels_g = []
for pt,typ,unit in labels:
    d = {"at":list(to_global(pt)),"type":typ}
    if unit is not None: d["unit"]=unit
    labels_g.append(d)
doors_g = [{"at":list(to_global(pt)),"width":wd,"kind":k} for pt,wd,k in doors]

lines_g = [outline_g.exterior, inner_g.exterior]
bands_g = []
for wl in walls_g:
    ls = LineString(wl['path']); t = wl['thickness']
    if t>0:
        b = ls.buffer(t/2, cap_style=2, join_style=2)
        bands_g.append(b); lines_g.append(b.exterior)
    else:
        lines_g.append(ls)
for c in cores_g: lines_g.append(c.exterior)
polys_g = list(polygonize(unary_union(lines_g)))
core_u_g = unary_union(cores_g); band_u_g = unary_union(bands_g)
free_g = [p for p in polys_g if not facade_g.contains(p.representative_point())
          and not band_u_g.contains(p.representative_point())
          and not core_u_g.contains(p.representative_point())]
def cell_g(pt):
    for p in free_g:
        if p.contains(Point(pt)): return p
    return None
totg={}; seeng=set(); unlg=[]
labcells=set()
for lg in labels_g:
    c = cell_g(lg['at'])
    if c is None: print("GLOBAL NO CELL", lg); continue
    labcells.add(id(c))
    if id(c) in seeng: continue
    seeng.add(id(c))
    u = lg.get('unit')
    if u is not None and lg['type']!='balcony': totg[u]=totg.get(u,0)+c.area
unlg=[p for p in free_g if id(p) not in labcells]
covg = outline_g.area - sum(p.area for p in unlg)
print("GLOBAL NET:", {k:round(v,2) for k,v in totg.items()})
print(f"GLOBAL coverage {covg/outline_g.area*100:.2f}%  unlabeled {[(round(p.area,3)) for p in unlg]}")
# wall/core overlap
for i,b in enumerate(bands_g):
    ov = b.intersection(core_u_g).area
    if ov>1e-6: print("WALL-CORE OVERLAP", i, round(ov,5))
# room touching core without wall: check each labeled cell boundary distance to core
for lg in labels_g:
    c = cell_g(lg['at'])
    if c is None: continue
    for cg in cores_g:
        if c.distance(cg) < 1e-6:
            # touching: is there wall band between? sample shared boundary
            shared = c.boundary.intersection(cg.boundary)
            if shared.length>0.02:
                print("ROOM TOUCHES CORE", lg['type'], lg.get('unit'), round(shared.length,3))
# connectivity check via doors
import collections
def side_cell(pt):
    for p in free_g:
        if p.contains(Point(pt)): return ('cell', id(p))
    for i,cg in enumerate(cores_g):
        if cg.contains(Point(pt)): return ('core', i)
    return None
edges=set()
for dg in doors_g:
    p=Point(dg['at']); best=None
    for wl in walls_g:
        ls=LineString(wl['path']); d=ls.distance(p)
        if d<=wl['thickness']/2+0.03:
            if best is None or d<best[0]: best=(d,ls,wl['thickness'])
    if best is None:
        print("DOOR NOT ON WALL", dg); continue
    _,ls,t=best
    # tangent from nearest segment
    coords=list(ls.coords); ni=ls.project(p)
    # find segment
    acc=0; tan=None
    for a,b in zip(coords[:-1],coords[1:]):
        seg=LineString([a,b]); L=seg.length
        if acc+L>=ni-1e-9:
            tan=((b[0]-a[0])/L,(b[1]-a[1])/L); break
        acc+=L
    if tan is None: tan=(1,0)
    nx,ny=-tan[1],tan[0]; off=t/2+0.12
    s1=side_cell((p.x+nx*off,p.y+ny*off)); s2=side_cell((p.x-nx*off,p.y-ny*off))
    if s1 and s2 and s1!=s2: edges.add((s1,s2))
    else: print("DOOR SIDES", dg, s1, s2)
# open-plan connections across zero-thickness walls
for wl in walls_g:
    if wl['thickness']!=0: continue
    ls=LineString(wl['path']); p=ls.interpolate(0.5,normalized=True)
    coords=list(ls.coords); tan=None
    ni=ls.project(p); acc=0
    for a,b in zip(coords[:-1],coords[1:]):
        seg=LineString([a,b]); L=seg.length
        if acc+L>=ni-1e-9: tan=((b[0]-a[0])/L,(b[1]-a[1])/L); break
        acc+=L
    if tan is None: continue
    nx,ny=-tan[1],tan[0]
    s1=side_cell((p.x+nx*0.06,p.y+ny*0.06)); s2=side_cell((p.x-nx*0.06,p.y-ny*0.06))
    if s1 and s2 and s1!=s2: edges.add((s1,s2))
adj=collections.defaultdict(set)
for a,b in edges: adj[a].add(b); adj[b].add(a)
# start from public corridor cell
start=None
for lg in labels_g:
    if lg['type']=='corridor' and 'unit' not in lg:
        start=('cell', id(cell_g(lg['at']))); break
seen={start}; stack=[start]
while stack:
    n=stack.pop()
    for m in adj[n]:
        if m not in seen: seen.add(m); stack.append(m)
missing=[]
for lg in labels_g:
    c=cell_g(lg['at'])
    if c and ('cell',id(c)) not in seen: missing.append((lg['type'],lg.get('unit')))
print("CONNECTIVITY missing:", missing)
print("stair core reached:", any(n[0]=='core' for n in seen))

json.dump({"facade":F,"walls":walls_g,"labels":labels_g,"doors":doors_g},
          open('/home/agent/work/layout.json','w'), indent=1)
print("wrote layout.json")
