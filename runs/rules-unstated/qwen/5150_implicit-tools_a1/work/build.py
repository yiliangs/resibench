import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize
from geom import DATA, OUTLINE, CORES, C, S, TH, uv, xy

FACADE = 0.30
WALLS_UV = []
def W(pts, t): WALLS_UV.append((pts, t))
SEEDS = []
def L(u, v, typ, unit=None): SEEDS.append((u, v, typ, unit))
DOORS_UV = []
def D(u, v, w, kind): DOORS_UV.append((u, v, w, kind))

# ---------------- global / demising ----------------
W([(23.45,-8.45),(23.45,4.05)], 0.20)          # unit1 west
W([(11.0,4.05),(17.0,4.05)], 0.15)             # unit0 west-mid / unit2
W([(17.0,-2.0),(17.0,5.95)], 0.15)             # public corridor west
W([(18.69,-0.61),(18.69,5.95)], 0.15)          # stair west
W([(11.0,5.95),(15.0,5.95)], 0.20)             # unit0 main south / stair top / corridor top
W([(16.2,5.95),(25.45,5.95)], 0.20)
W([(17.0,-2.0),(23.45,-2.0)], 0.15)            # corridor leg south
W([(18.69,-0.61),(23.36,-0.61)], 0.15)         # stair south

# ---------------- unit 0 (5.5, 127) ----------------
W([(15.0,4.05),(15.0,16.1)], 0.12)             # hall spine west
W([(17.0,4.05),(17.0,5.95)], 0.12)             # hall spine east (lower)
W([(16.2,7.0),(16.2,9.3)], 0.12)               # spine east (mid)
W([(16.2,10.5),(16.2,16.1)], 0.12)             # spine east (upper)
W([(16.2,7.0),(19.0,7.0)], 0.12)               # stub / bath
W([(11.0,9.3),(15.0,9.3)], 0.12)               # bed3 / bed2
W([(11.0,12.5),(15.0,12.5)], 0.12)             # bed2 / bed1
W([(16.2,9.3),(19.0,9.3)], 0.12)               # hall arm south / bath
W([(16.2,10.5),(19.0,10.5)], 0.12)             # hall arm north / bed4
W([(19.0,5.95),(19.0,16.1)], 0.12)             # living west
W([(19.0,9.3),(25.45,9.3)], 0.0)               # living / kitchen+dining open
W([(22.0,5.95),(22.0,9.45)], 0.12)             # kitchen / dining
W([(21.5,14.5),(25.45,14.5)], 0.15)            # loggia
W([(21.5,14.5),(21.5,16.15)], 0.15)
L(13.0,14.3,'bedroom',0)
L(13.0,10.7,'bedroom',0)
L(13.0,7.4,'bedroom',0)
L(17.6,13.5,'bedroom',0)
L(15.6,12.0,'corridor',0)
L(17.6,8.4,'bathroom',0)
L(22.0,12.5,'living',0)
L(20.5,7.5,'kitchen',0)
L(23.7,7.5,'dining',0)
L(13.0,5.0,'bathroom',0)
L(23.5,15.3,'balcony',0)
D(17.8,5.95,1.0,'entrance')
D(15.0,14.3,0.85,'room')
D(15.0,10.7,0.85,'room')
D(15.0,8.2,0.85,'room')
D(16.2,13.5,0.85,'room')
D(16.2,8.4,0.8,'room')
D(19.0,9.9,0.9,'room')
D(15.0,5.0,0.8,'room')
D(23.5,14.5,0.9,'room')

# ---------------- unit 2 (3.5, 87) ----------------
W([(15.0,-8.45),(15.0,-2.0)], 0.12)            # bed1+dining / living+hall
W([(11.0,-4.5),(15.0,-4.5)], 0.12)             # bed1 / dining
W([(15.0,-4.5),(23.45,-4.5)], 0.0)             # living / hall+kitchen open
W([(19.0,-4.65),(19.0,-2.0)], 0.12)            # hall / kitchen
W([(11.0,-2.0),(15.0,-2.0)], 0.12)             # south strip / west block
W([(13.5,-2.0),(13.5,4.05)], 0.12)             # west block spine
W([(11.0,0.0),(13.5,0.0)], 0.12)               # store / bath
W([(13.5,0.5),(17.0,0.5)], 0.12)               # hall / bed2
W([(15.5,-8.45),(15.5,-7.0)], 0.15)            # loggia
W([(15.5,-7.0),(23.45,-7.0)], 0.15)
L(19.5,-5.8,'living',2)
L(21.0,-3.2,'kitchen',2)
L(13.0,-6.5,'bedroom',2)
L(13.0,-3.2,'dining',2)
L(17.0,-3.2,'corridor',2)
L(12.2,-1.0,'storeroom',2)
L(12.2,2.0,'bathroom',2)
L(15.3,2.5,'bedroom',2)
L(19.5,-7.7,'balcony',2)
D(17.0,-1.0,1.0,'entrance')
D(13.0,-4.5,0.85,'room')
D(15.0,-3.2,0.85,'room')
D(13.5,-1.0,0.8,'room')
D(13.5,0.25,0.8,'room')
D(15.3,0.5,0.85,'room')
D(19.5,-7.0,0.9,'room')

# ---------------- unit 1 (4.5, 104) ----------------
W([(23.45,-4.6),(33.4,-4.6)], 0.12)            # bedrooms / hall
W([(27.0,-8.45),(27.0,-4.6)], 0.12)            # bed1 / bed2
W([(30.2,-8.45),(30.2,-4.6)], 0.12)            # bed2 / bed3
W([(24.7,-3.4),(24.7,4.05)], 0.12)             # living west / storage east (stub open to hall)
W([(23.45,-0.61),(24.7,-0.61)], 0.12)          # stub / storage
W([(24.7,-3.4),(33.4,-3.4)], 0.12)             # hall / living
W([(24.7,0.5),(30.0,0.5)], 0.12)               # living / bath+store
W([(30.0,0.5),(33.4,0.5)], 0.0)                # living / kitchen open
W([(27.5,0.5),(27.5,4.05)], 0.12)              # bath / store
W([(30.0,0.35),(30.0,4.05)], 0.12)             # store / kitchen
W([(33.4,-8.45),(33.4,4.05)], 0.15)            # loggia west
W([(28.0,-3.4),(28.0,-1.4)], 0.12)             # shaft closet
W([(29.6,-3.4),(29.6,-1.4)], 0.12)
W([(28.0,-1.4),(29.6,-1.4)], 0.12)
L(28.3,-3.0,'storeroom',1)
D(28.8,-3.4,0.8,'room')
L(25.2,-6.5,'bedroom',1)
L(28.7,-6.5,'bedroom',1)
L(31.9,-6.5,'bedroom',1)
L(29.0,-4.0,'corridor',1)
L(31.0,-1.5,'living',1)
L(26.0,2.2,'bathroom',1)
L(28.7,2.2,'storeroom',1)
L(31.7,2.2,'kitchen',1)
L(24.0,2.0,'storeroom',1)
L(34.6,-2.0,'balcony',1)
D(23.45,-1.3,1.0,'entrance')
D(25.2,-4.6,0.85,'room')
D(28.7,-4.6,0.85,'room')
D(31.9,-4.6,0.85,'room')
D(31.5,-3.4,0.9,'room')
D(26.0,0.5,0.8,'room')
D(28.7,0.5,0.8,'room')
D(24.0,-0.61,0.8,'room')
D(33.4,-1.5,0.9,'room')

# public corridor
L(17.8,3.0,'corridor')
D(18.69,4.9,1.0,'room')   # corridor -> stair landing

# shaft rings
W([(11.44,1.55),(11.81,1.55),(11.81,2.27),(11.44,2.27),(11.44,1.55)], 0.10)
W([(28.50,-2.37),(29.02,-2.37),(29.02,-2.09),(28.50,-2.09),(28.50,-2.37)], 0.10)

# ---------------- measure ----------------
def to_xy_path(pts): return [[round(a,2) for a in xy(u,v)] for u,v in pts]
facade_band = OUTLINE.difference(OUTLINE.buffer(-FACADE))
wall_polys = [LineString([xy(u,v) for u,v in pts]).buffer(t/2.0, cap_style=2, join_style=2)
              for pts,t in WALLS_UV if t>0]
walls_union = unary_union(wall_polys)
cores_union = unary_union(CORES)
free = OUTLINE.difference(facade_band).difference(walls_union).difference(cores_union)
zero_lines = [LineString([xy(u,v) for u,v in pts]) for pts,t in WALLS_UV if t<=0]
if zero_lines:
    free = free.difference(unary_union([z.buffer(0.0005, cap_style=2) for z in zero_lines]))
cells = [g for g in (free.geoms if hasattr(free,'geoms') else [free]) if g.area>0.02]

labels_out = []
unit_net = {0:0.0,1:0.0,2:0.0}
used = set(); report = []; seed_cell = {}
for si,(u,v,typ,unit) in enumerate(SEEDS):
    p = Point(xy(u,v)); hit=None
    for i,c in enumerate(cells):
        if c.contains(p): hit=i; break
    if hit is None:
        report.append(f'  SEED MISS {typ} u{unit} ({u},{v})'); continue
    used.add(hit); seed_cell[si]=hit; a=cells[hit].area
    labels_out.append({'at':[round(x,2) for x in xy(u,v)],'type':typ, **({'unit':unit} if unit is not None else {})})
    if unit is not None and typ!='balcony': unit_net[unit]+=a
    report.append(f'  {typ:10s} u{unit} {a:6.2f}')
unused=[c for i,c in enumerate(cells) if i not in used]
ua=sum(c.area for c in unused); cov=1-ua/OUTLINE.area
print('NET', {k:round(v,1) for k,v in unit_net.items()}, 'targets 127/104/87')
print('unused', round(ua,2), 'coverage', round(cov*100,2))
print('\n'.join(report))
for c in unused:
    rp=c.representative_point(); uu,vv=uv(rp.x,rp.y)
    if c.area>0.05: print(f'  UNUSED {c.area:5.2f} uv({uu:.2f},{vv:.2f})')

# door adjacency / connectivity
import collections
def cell_at(x,y):
    p=Point(x,y)
    for i,c in enumerate(cells):
        if c.contains(p): return i
    return None
adj=collections.defaultdict(set)
door_info=[]
for (u,v,w,k) in DOORS_UV:
    x,y=xy(u,v)
    # find wall direction: sample perpendicular offsets
    best=None
    for ang in [0, math.pi/2, TH, TH+math.pi/2]:
        dx,dy=math.cos(ang)*0.25, math.sin(ang)*0.25
        a=cell_at(x+dx,y+dy); b=cell_at(x-dx,y-dy)
        if a is not None and b is not None and a!=b:
            best=(a,b); break
    if best is None:
        door_info.append(f'  DOOR FLOAT ({u},{v}) {k}'); continue
    a,b=best; adj[a].add(b); adj[b].add(a)
    door_info.append((a,b,k,u,v))
print('DOORS:')
for di in door_info:
    if isinstance(di,str): print(di); continue
    a,b,k,u,v=di
    ta=next((f'{t}{uu}' for s,(uu,vv,t,uu2) in enumerate(SEEDS) if seed_cell.get(s)==a for uu in [uu2]), '?')
    tb=next((f'{t}{uu}' for s,(uu,vv,t,uu2) in enumerate(SEEDS) if seed_cell.get(s)==b for uu in [uu2]), '?')
    print(f'  {k:8s} ({u},{v}) {ta} <-> {tb}')

walls_out=[{'path':to_xy_path(pts),'thickness':t} for pts,t in WALLS_UV]
doors_out=[{'at':[round(x,2) for x in xy(u,v)],'width':w,'kind':k} for u,v,w,k in DOORS_UV]
json.dump({'facade':FACADE,'walls':walls_out,'labels':labels_out,'doors':doors_out},
          open('/home/agent/work/layout.json','w'), indent=1)

# ---------------- plot ----------------
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MP
fig,ax=plt.subplots(figsize=(14,12))
ax.add_patch(MP(list(OUTLINE.exterior.coords), fill=False, ec='k', lw=2))
colors={0:'#cfe3ff',1:'#d8f5d0',2:'#ffe6c7',None:'#eeeeee'}
for i,c in enumerate(cells):
    lab=None
    for (u,v,typ,unit) in SEEDS:
        if c.contains(Point(xy(u,v))): lab=(typ,unit); break
    col = colors.get(lab[1] if lab else None,'#f7d6d6')
    ax.add_patch(MP(list(c.exterior.coords), fc=col, ec='none', alpha=0.9))
    rp=c.representative_point()
    if lab: ax.text(rp.x,rp.y,f'{lab[0]}\n{c.area:.1f}',ha='center',va='center',fontsize=6)
for cp in CORES:
    ax.add_patch(MP(list(cp.exterior.coords), fc='#888', ec='k'))
for pts,t in WALLS_UV:
    if t>0:
        b=LineString([xy(u,v) for u,v in pts]).buffer(t/2,cap_style=2,join_style=2)
        for g in (b.geoms if hasattr(b,'geoms') else [b]):
            ax.add_patch(MP(list(g.exterior.coords), fc='#333', ec='none'))
for u,v,w,k in DOORS_UV:
    x,y=xy(u,v); ax.plot(x,y,'r+',ms=8)
ax.set_aspect('equal'); ax.autoscale()
plt.tight_layout(); plt.savefig('/home/agent/work/plan.png', dpi=110)
print('plot saved')
