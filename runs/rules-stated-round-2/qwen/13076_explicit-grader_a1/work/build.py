import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
ang = math.atan2(1.87-5.29, 10.63-2.11)
c0, s0 = math.cos(-ang), math.sin(-ang)
def to_local(p):
    x,y=p; return (x*c0-y*s0, x*s0+y*c0)
lo=[to_local(p) for p in data['outline']]
x0=min(p[0] for p in lo); y0=min(p[1] for p in lo)
def L(p):
    q=to_local(p); return (q[0]-x0, q[1]-y0)
def W(p):
    x,y=p; x+=x0; y+=y0
    ca,sa=math.cos(ang),math.sin(ang)
    return (round(x*ca-y*sa,2), round(x*sa+y*ca,2))

outline_local = Polygon([L(p) for p in data['outline']])
cores_local = [Polygon([L(p) for p in c['polygon']]) for c in data['cores']]
FAC=0.35

walls=[]
def wall(pts,t): walls.append((pts,t))
# ---- core walls (overlap cores ~0.1 to seal slivers) ----
wall([(6.546,8.036),(7.6,8.036)],0.3)          # stair bottom, left of opening
wall([(9.0,8.036),(11.114,8.036)],0.3)         # stair bottom, right of opening
wall([(5.649,8.203),(6.546,8.203)],0.3)        # stair bottom-left step
wall([(5.615,8.15),(5.615,10.8)],0.33)         # stair left / plate-left sliver
wall([(11.064,7.987),(11.064,8.875)],0.3)      # stair notch left
wall([(11.124,8.825),(13.031,8.825)],0.3)      # stair notch bottom
wall([(13.081,8.875),(13.081,9.273)],0.3)      # stair right (below elevator)
wall([(13.1235,9.273),(13.1235,10.79)],0.185)  # stair-right / elevator-left gap
wall([(5.664,10.84),(17.69,10.84)],0.3)        # core top wall (centerline outside core)
wall([(14.493,9.27),(14.493,10.79)],0.3)       # elevator-right / shaft-left gap
wall([(13.216,9.225),(15.123,9.225)],0.3)      # elevator+shaft bottom
wall([(14.973,9.075),(14.973,10.766)],0.3)     # shaft right
wall([(4.9,8.05),(6.85,8.05)],0.25)            # bedroomA bump top / stair step
# ---- demising unit0 / unit1 ----
wall([(12.05,4.5),(13.08,4.5)],0.2)
wall([(13.08,5.85),(15.19,5.85)],0.2)
wall([(13.08,4.5),(13.08,9.075)],0.2)
# ---- unit0 internal ----
wall([(0.3,4.55),(6.75,4.55)],0.1)             # bedroomB top / bedroomA bottom
wall([(4.55,0.3),(4.55,4.55)],0.1)             # bedroomB / living
wall([(12.05,0.3),(12.05,4.5)],0.1)            # living / kitchen
wall([(10.0,4.55),(12.05,4.55)],0.1)           # living top east / bath bottom
wall([(6.75,5.15),(10.0,5.15)],0.1)            # living bump top / hall bottom
wall([(6.75,4.55),(6.75,6.35)],0.1)            # bedroomA east / living bump + hall
wall([(10.0,4.55),(10.0,6.35)],0.1)            # hall / bath
wall([(6.75,6.35),(11.16,6.35)],0.1)           # hall top / corridor bottom (seal to 11.16)
wall([(6.8,6.35),(6.8,7.986)],0.1)             # corridor west / bedroomA bump
wall([(11.11,6.3),(11.11,7.987)],0.1)          # corridor east / bath bump
# ---- unit1 internal ----
wall([(10.975,10.89),(10.975,18.0)],0.1)       # living east / hall+column
wall([(5.78,18.0),(11.05,18.0)],0.0)           # kitchen open to living (full open boundary)
wall([(11.05,18.0),(11.05,19.24)],0.1)         # kitchen east / storage2 (door here)
wall([(11.05,16.6),(11.05,19.24)],0.1)         # storage2 west
wall([(11.0,12.29),(13.39,12.29)],0.1)         # hall main north
wall([(13.39,13.5),(16.05,13.5)],0.1)          # hall bump north / bedroom2 south
wall([(16.05,10.89),(16.05,13.5)],0.1)         # hall east / bath3
wall([(13.34,12.3),(13.34,19.24)],0.1)         # column east / bedroom2
wall([(11.0,14.525),(13.34,14.525)],0.1)       # bath2 / storage
wall([(11.0,16.575),(13.34,16.575)],0.1)       # storage / storage2
wall([(16.05,13.5),(17.34,13.5)],0.1)          # bath3 north / bedroom2

labels=[
 (2.4,2.4,'bedroom',0),(8.0,2.4,'living',0),(14.2,2.4,'kitchen',0),
 (2.5,6.2,'bedroom',0),(7.5,5.8,'corridor',0),(12.0,5.5,'bathroom',0),
 (8.8,7.2,'corridor',None),
 (8.0,14.0,'living',1),(7.5,19.2,'kitchen',1),(15.5,16.5,'bedroom',1),
 (13.0,11.6,'corridor',1),(12.0,13.4,'bathroom',1),(12.0,15.5,'storeroom',1),
 (12.0,17.8,'storeroom',1),(15.5,7.5,'bedroom',1),(16.7,11.8,'bathroom',1),
]
doors=[
 (8.3,6.35,1.0,'entrance'),(4.55,2.4,0.9,'room'),(12.05,2.4,1.5,'room'),
 (6.75,5.9,0.9,'room'),(7.0,5.15,0.9,'room'),(10.0,5.9,0.9,'room'),
 (12.3,10.84,1.0,'entrance'),(10.975,11.6,0.9,'room'),(11.05,18.6,0.9,'room'),
 (11.4,12.29,0.9,'room'),(14.5,13.5,0.9,'room'),(13.34,15.5,0.9,'room'),
 (13.34,17.8,0.9,'room'),(15.55,10.84,0.9,'room'),(16.05,11.8,0.9,'room'),
]

out={"facade":FAC,
 "walls":[{"path":[W(p) for p in pts],"thickness":t} for pts,t in walls],
 "labels":[{"at":W((x,y)),"type":ty,**({} if u is None else {"unit":u})} for x,y,ty,u in labels],
 "doors":[{"at":W((x,y)),"width":w,"kind":k} for x,y,w,k in doors]}
json.dump(out,open('/home/agent/work/layout.json','w'))

facade_band = outline_local.difference(outline_local.buffer(-FAC))
wall_polys=[LineString(pts).buffer(max(t,0.01)/2,cap_style=2) for pts,t in walls]
walls_u=unary_union(wall_polys)
cores_u=unary_union(cores_local)
free = outline_local.difference(facade_band).difference(walls_u).difference(cores_u)
comps=[free] if free.geom_type=='Polygon' else list(free.geoms)
comps=[c for c in comps if c.area>0.05]
print("num components",len(comps))
tot={0:0.0,1:0.0}
for x,y,ty,u in labels:
    hit=[cp for cp in comps if cp.contains(Point(x,y))]
    if not hit:
        print("LABEL MISS",x,y,ty,u); continue
    a=hit[0].area
    mr=hit[0].minimum_rotated_rectangle
    mc=list(mr.exterior.coords)
    e1=math.hypot(mc[1][0]-mc[0][0],mc[1][1]-mc[0][1])
    e2=math.hypot(mc[2][0]-mc[1][0],mc[2][1]-mc[1][1])
    sh,lg=sorted([e1,e2])
    fill=a/mr.area if mr.area else 0
    op=hit[0].buffer(-0.75).buffer(0.75).intersection(hit[0])
    cov=op.area/a if a else 0
    print(f"{ty:10s} u{u} area {a:6.2f} short {sh:4.2f} long {lg:4.2f} fill {fill:.3f} prop {sh/lg:.3f} cov {cov:.3f}")
    if u is not None and ty!='balcony': tot[u]+=a
print("net unit0",round(tot[0],2),"net unit1",round(tot[1],2))
claimed=set()
for x,y,ty,u in labels:
    for i,cp in enumerate(comps):
        if cp.contains(Point(x,y)): claimed.add(i)
for i,cp in enumerate(comps):
    if i not in claimed:
        print("UNCLAIMED area",round(cp.area,3),"bounds",[round(v,2) for v in cp.bounds])
