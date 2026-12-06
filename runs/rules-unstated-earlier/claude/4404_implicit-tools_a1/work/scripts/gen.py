import json, math, sys
sys.path.insert(0,'/home/agent/work')
from data import d, TH
from shapely.geometry import Polygon, box, LineString, Point, MultiLineString
from shapely.ops import unary_union, linemerge
from shapely import affinity
c,s=math.cos(TH),math.sin(TH)
def toL(p): x,y=p; return (x*c+y*s, -x*s+y*c)
def toW(p): u,v=p; return (round(u*c-v*s,2), round(u*s+v*c,2))
F=0.18; TT=0.26; TN=0.1
O=Polygon([toL(p) for p in d['outline']])
MID=max(getattr(O.buffer(-F/2, join_style=2),"geoms",[O.buffer(-F/2, join_style=2)]),key=lambda g:g.area)
cores=[(co['type'],Polygon([toL(p) for p in co['polygon']])) for co in d['cores']]
stairs=[g for t,g in cores if t=='staircase']
def B(*a): return box(*a)
def U(*bs): return unary_union(bs)
Lb,Yb,CNt,Lb2,CNt3=13.4,23.4,38.2,14.2,38.5
DEAD=box(8.5,46.39,11.415,48)
# buried shafts: (line, thickness)
buried=[ (LineString([(9.225,6.3),(9.225,8.9)]),0.4),
         (LineString([(9.45,28.875),(11.415,28.875)]),0.42),
         (LineString([(9.45,30.915),(11.415,30.915)]),0.38),
         (LineString([(9.45,39.95),(11.415,39.95)]),0.36),
         (LineString([(9.455,46.39),(9.455,47.6)]),0.2),
         (LineString([(11.2,46.39),(11.2,47.6)]),0.45),
         (LineString([(16.93,33.915),(16.93,36.54)]),0.12)]
buriedpolys=[l.buffer(t/2,cap_style=2) for l,t in buried]
def isburied(g): return any(bp.buffer(0.001).contains(g) for bp in buriedpolys)
ring_cores=[g for t,g in cores if not isburied(g)]
R=[]  # rooms: (unit, type, geom)
def room(u,t,g): R.append([u,t,g])
# ---------- unit 0 SW 4.5
room(0,'living',B(0,-1,5.4,4.6)); room(0,'kitchen',B(5.4,-1,9.6,4.6))
room(0,'corridor',U(B(4.05,4.6,9.6,5.8),B(4.05,5.8,5.415,Lb)))
room(0,'bedroom',B(0,4.6,4.05,8.3)); room(0,'bedroom',B(0,8.3,4.05,Lb))
room(0,'bathroom',B(5.415,5.8,7.3,9.5)); room(0,'bathroom',B(7.3,5.8,9.225,9.5))
room(0,'bedroom',B(0,Lb,5.415,17.2))
# ---------- unit 1 SE 3.5
room(1,'living',B(12.7,-1,18,4.0)); room(1,'bedroom',B(9.6,-1,12.7,4.0))
room(1,'kitchen',B(14.45,4.0,18,7.4))
room(1,'corridor',U(B(9.6,4.0,14.45,5.4),B(13.025,5.4,14.45,Lb)))
room(1,'bathroom',U(B(9.225,5.8,11.6,9.5),B(9.6,5.4,11.6,5.8))); room(1,'storeroom',B(11.6,5.4,13.025,9.5))
room(1,'bedroom',B(14.45,7.4,18,Lb))
# ---------- lobby S
room(None,'corridor',B(5.415,11.64,13.025,Lb2))
# ---------- unit 2 4.5
room(2,'bathroom',B(5.415,Lb2,8.0,17.2))
room(2,'corridor',U(B(8.0,Lb2,9.4,17.2),B(6.2,17.2,13.4,18.6),B(6.2,18.6,7.6,20.2)))
room(2,'storeroom',B(9.4,Lb2,10.6,17.2)); room(2,'bathroom',B(10.6,Lb2,12.4,17.2))
room(2,'bedroom',U(B(12.4,Lb2,13.025,17.2),B(13.025,Lb,18,17.2))); room(2,'bedroom',B(0,17.2,6.2,20.2)); room(2,'bedroom',B(0,20.2,7.6,Yb))
room(2,'kitchen',B(7.6,18.6,12.0,Yb)); room(2,'living',U(B(12.0,18.6,18,Yb),B(13.4,17.2,18,18.6)))
# ---------- unit 5 3.5 east
room(5,'corridor',U(B(11.415,25.4,12.75,33.915)))
room(5,'bedroom',B(12.75,Yb,18,26.6)); room(5,'bedroom',B(12.75,26.6,18,29.5)); room(5,'living',B(12.75,29.5,18,34.5))
room(5,'kitchen',B(9.45,Yb,12.75,25.4)); room(5,'bathroom',B(9.45,25.4,11.415,28.875)); room(5,'storeroom',B(9.45,28.875,11.415,30.915))
# ---------- unit 6 3.5 west
room(6,'bedroom',B(0,Yb,8.1,26.8)); room(6,'bedroom',B(0,26.8,8.1,30.2)); room(6,'bathroom',B(0,30.2,8.1,32.2))
room(6,'kitchen',B(0,32.2,8.1,34.4)); room(6,'living',B(0,34.4,9.45,CNt)); room(6,'corridor',B(8.1,Yb,9.45,34.4))
# ---------- corridor N
room(None,'corridor',U(B(9.45,30.915,11.415,39.95),B(11.29,36.54,18,CNt3)))
# ---------- unit 4 1.5
room(4,'corridor',B(7.6,CNt,9.45,41.6)); room(4,'bathroom',B(0,CNt,7.6,40.5)); room(4,'kitchen',B(0,40.5,7.6,42.6))
room(4,'living',U(B(0,42.6,9.45,48),B(7.6,41.6,9.45,42.6)))
# ---------- unit 3 2.5
room(3,'corridor',B(11.415,CNt3,13.4,41.2)); room(3,'bedroom',B(13.4,CNt3,18,42.3)); room(3,'bathroom',B(9.45,39.95,11.415,43.0))
room(3,'kitchen',B(9.45,43.0,11.415,48)); room(3,'living',U(B(11.415,42.3,18,48),B(11.415,41.2,13.4,42.3)))

DOORS=[ # (unitA roomindex or name), we refer by index into R
]
def fin():
    cb=unary_union([g.buffer(0.125,join_style=2) for g in ring_cores])
    for r in R:
        g=r[2].intersection(MID).difference(DEAD)
        if r[0] is None: g=g.difference(unary_union([cg for t,cg in cores]))
        g=g.difference(cb) if r[0] is not None else g.difference(unary_union([g2.buffer(0.125,join_style=2) for t,g2 in cores if t!='staircase' and not isburied(g2)]))
        if g.geom_type!='Polygon':
            parts=sorted(getattr(g,'geoms',[g]),key=lambda p:-p.area); 
            if len(parts)>1 and parts[1].area>0.05: print('WARN multipart',r[0],r[1],[round(p.area,2) for p in parts])
            g=parts[0]
        r[2]=g
fin()

def lines_of(g):
    b=g.boundary
    return b
facade_cut=MID.exterior.buffer(0.005)
stair_cut=unary_union([sg.exterior.buffer(0.005) for sg in stairs])
units=sorted(set(r[0] for r in R if r[0] is not None))
thick=[]
for u in units:
    ug=unary_union([r[2].buffer(0.002,join_style=2) for r in R if r[0]==u]).buffer(-0.002,join_style=2)
    thick.append(ug.boundary)
for r in R:
    if r[0] is None: thick.append(r[2].boundary)
thickL=unary_union(thick).difference(facade_cut).difference(stair_cut)
thinL=unary_union([r[2].boundary for r in R]).difference(facade_cut).difference(stair_cut).difference(thickL.buffer(0.02))
def explode(g):
    g=linemerge(g) if g.geom_type in('MultiLineString',) else g
    if g.geom_type=='LineString': return [g]
    if g.geom_type=='GeometryCollection': 
        out=[]
        for x in g.geoms: out+=explode(x)
        return out
    return [x for x in g.geoms if x.geom_type=='LineString']
walls=[]
for l in explode(thickL):
    if l.length<0.03: continue
    walls.append({'path':[toW(p) for p in l.simplify(0.001).coords],'thickness':TT})
for l in explode(thinL):
    if l.length<0.05: continue
    walls.append({'path':[toW(p) for p in l.simplify(0.001).coords],'thickness':TN})
for l,t in buried:
    walls.append({'path':[toW(p) for p in l.coords],'thickness':t})
labels=[]
for u,t,g in R:
    p=g.buffer(-0.25).representative_point() if not g.buffer(-0.25).is_empty else g.representative_point()
    lab={'at':list(toW((p.x,p.y))),'type':t}
    if u is not None: lab['unit']=u
    labels.append(lab)

E,Rm='entrance','room'
DL=[(5.415,12.55,1.0,E),(4.75,4.6,0.9,Rm),(7.3,4.6,0.9,Rm),(5.4,2.4,1.8,Rm),(4.05,7.0,0.85,Rm),(4.05,10.0,0.85,Rm),
(6.35,5.8,0.8,Rm),(8.1,5.8,0.8,Rm),(4.73,Lb,0.85,Rm),
(13.025,12.55,1.0,E),(11.0,4.0,0.85,Rm),(13.5,4.0,0.9,Rm),(14.45,4.7,0.85,Rm),(16.0,4.0,1.6,Rm),(10.4,5.4,0.8,Rm),(12.3,5.4,0.8,Rm),(14.45,9.0,0.85,Rm),
(8.7,Lb2,1.0,E),(8.0,15.5,0.8,Rm),(9.4,15.7,0.8,Rm),(11.5,17.2,0.8,Rm),(12.9,17.2,0.85,Rm),(6.2,19.0,0.85,Rm),(6.9,20.2,0.85,Rm),(9.0,18.6,0.9,Rm),(12.7,18.6,0.9,Rm),(12.0,21.5,1.6,Rm),
(11.415,32.4,1.0,E),(12.75,26.0,0.85,Rm),(12.75,28.0,0.85,Rm),(12.75,31.5,0.9,Rm),(12.1,25.4,0.85,Rm),(11.415,27.1,0.8,Rm),(11.415,29.9,0.8,Rm),
(9.45,33.2,1.0,E),(8.1,25.1,0.85,Rm),(8.1,28.5,0.85,Rm),(8.1,31.2,0.8,Rm),(8.1,33.3,0.85,Rm),(8.77,34.4,0.85,Rm),(6.0,34.4,1.4,Rm),
(9.45,39.0,1.0,E),(7.6,39.3,0.8,Rm),(7.6,41.1,0.8,Rm),(8.5,41.6,0.9,Rm),(6.0,42.6,1.4,Rm),
(12.4,CNt3,1.0,E),(13.4,40.2,0.85,Rm),(11.415,40.65,0.8,Rm),(12.4,41.2,0.9,Rm),(11.415,44.5,0.9,Rm)]
doors=[{'at':list(toW((x,y))),'width':w,'kind':k} for x,y,w,k in DL]
out={'facade':F,'walls':walls,'labels':labels,'doors':doors}
json.dump(out,open('/home/agent/work/layout.json','w'))
print(len(walls),len(labels),len(doors))
