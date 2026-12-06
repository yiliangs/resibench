import json, math
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union, transform
from shapely import affinity
exec(open('/home/agent/work/build.py').read().split("# ---- free space model")[0])

# labels in UV: (u,v,type,unit)  unit=None for public corridor
labels_uv=[
 (6.0,2.0,'living',0),(9.7,0.5,'kitchen',0),(7.6,8.2,'bedroom',0),(6.4,5.2,'bathroom',0),(9.0,3.0,'corridor',0),
 (7.6,12.0,'living',2),(5.8,21.0,'bedroom',2),(6.3,16.0,'kitchen',2),(8.7,15.2,'bathroom',2),(8.7,17.4,'storeroom',2),
 (17.0,19.5,'living',1),(18.0,16.0,'kitchen',1),(10.0,22.5,'bedroom',1),(14.2,22.5,'bedroom',1),(19.0,22.5,'bedroom',1),(9.0,19.4,'bathroom',1),
 (13.5,0.8,'living',3),(18.7,1.0,'bedroom',3),(20.0,4.2,'kitchen',3),(17.4,4.2,'bathroom',3),(13.5,4.0,'corridor',3),
 (10.7,12.0,'corridor',None),
]
# doors in UV: (u,v,width,kind,dir) dir 'v'=vertical wall,'h'=horizontal wall
doors_uv=[
 (10.0,5.2,0.9,'entrance','v'),(10.0,12.0,0.9,'entrance','v'),(11.33,4.5,0.9,'entrance','v'),(10.7,18.3,0.9,'entrance','h'),
 (11.33,12.0,1.0,'room','v'),  # corridor -> stair egress
 (8.0,2.5,0.8,'room','v'),(9.5,1.6,0.8,'room','h'),(8.5,6.4,0.8,'room','h'),(7.6,5.2,0.7,'room','v'),
 (6.3,14.2,0.8,'room','h'),(8.7,14.2,0.7,'room','h'),(6.3,18.3,0.8,'room','h'),(8.7,16.5,0.7,'room','h'),
 (12.0,19.5,0.8,'room','v'),(11.0,20.5,0.8,'room','h'),(10.0,19.5,0.7,'room','v'),(14.2,21.0,0.8,'room','h'),(19.0,21.0,0.8,'room','h'),(18.0,17.34,0.8,'room','h'),
 (13.5,2.2,0.8,'room','h'),(16.0,1.0,0.8,'room','v'),(16.0,4.2,0.8,'room','v'),(18.8,4.2,0.7,'room','v'),
]

def wallbuf(walls):
    return unary_union([l.buffer(t/2,cap_style=2,join_style=2) for l,t in walls if t>0]+[coreU])
def cut_doors(wb):
    cuts=[]
    for (u,v,w,kind,d) in doors_uv:
        if d=='v': cuts.append(box(u-0.2,v-w/2,u+0.2,v+w/2))
        else: cuts.append(box(u-w/2,v-0.2,u+w/2,v+0.2))
    return wb.difference(unary_union(cuts))

wb0=wallbuf(allw)
free0=inner.difference(wb0)
comps0=[c for c in (free0.geoms if free0.geom_type=='MultiPolygon' else [free0]) if c.area>0.2]
# unit net areas
def unit_of(u,v):
    for k,R in regions.items():
        if k=='COR':continue
        if R.contains(Point(u,v)): return k
    return None
nets={'U0':0,'U1':0,'U2':0,'U3':0}
for c in comps0:
    cen=c.representative_point(); k=unit_of(cen.x,cen.y)
    if k: nets[k]+=c.area
print('NET AREAS:',{k:round(v,2) for k,v in nets.items()},'targets U0=57 U1=89 U2=55 U3=55')

# door-aware connectivity
wbc=cut_doors(wb0)
freec=inner.difference(wbc)
compsc=[c for c in (freec.geoms if freec.geom_type=='MultiPolygon' else [freec]) if c.area>0.2]
def comp_at(u,v,comps):
    p=Point(u,v)
    for i,c in enumerate(comps):
        if c.contains(p): return i
    return -1
cor=comp_at(10.7,12.0,compsc)
print('corridor comp',cor)
for k,(u,v) in {'U0':(6,2),'U1':(17,19.5),'U2':(7.6,12),'U3':(13.5,4)}.items():
    print(k,'comp',comp_at(u,v,compsc),'connected to corridor?',comp_at(u,v,compsc)==cor)
# check every label room connects to corridor (same unit reachable)
print('--- label room connectivity ---')
for (u,v,t,un) in labels_uv:
    ci=comp_at(u,v,compsc)
    print(f'  {t} u{un} comp{ci} reachCor={ci==cor}')
# egress: corridor touches stair hull at egress door (wall cut)
egress_open = not wb0.contains(Point(11.33,12.0)) or wbc.contains(Point(11.33,12.0))==False
print('egress door cut open:', not wbc.contains(Point(11.33,12.0)))
# corridor adjacent to stair hull?
corcomp=[c for c in compsc if c.contains(Point(10.7,12.0))][0]
print('corridor touches stair hull:', corcomp.boundary.distance(coreU)<0.05)

# ---- write layout.json in XY ----
def r2(x): return round(x,2)
walls_out=[]
for l,t in allw:
    pts=[[r2(a),r2(b)] for a,b in transform(inv,l).coords]
    walls_out.append({'path':pts,'thickness':t})
labels_out=[]
for (u,v,t,un) in labels_uv:
    x,y=inv(u,v); d={'at':[r2(x),r2(y)],'type':t}
    if un is not None: d['unit']=un
    labels_out.append(d)
doors_out=[]
for (u,v,w,kind,d) in doors_uv:
    x,y=inv(u,v); doors_out.append({'at':[r2(x),r2(y)],'width':w,'kind':kind})
out={'facade':0.3,'walls':walls_out,'labels':labels_out,'doors':doors_out}
json.dump(out,open('/home/agent/work/layout.json','w'),indent=1)
print('wrote layout.json: walls',len(walls_out),'labels',len(labels_out),'doors',len(doors_out))
