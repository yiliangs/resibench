import numpy as np, math, json
from shapely.geometry import Polygon, Point, LineString, MultiPolygon, box
from shapely.ops import unary_union

outline=[[0.17,5.82],[0.0,5.88],[3.11,14.27],[3.94,16.52],[4.04,16.48],[4.05,16.51],[11.03,13.92],[12.54,13.36],[12.66,13.7],[12.73,13.88],[13.02,14.65],[13.17,15.08],[13.18,15.08],[13.26,15.3],[22.28,11.96],[22.61,11.84],[18.76,1.46],[18.75,1.46],[18.66,1.21],[18.65,1.19],[16.83,1.86],[16.34,2.04],[15.58,0.0],[14.63,0.35],[13.13,0.91],[13.42,1.71],[9.3,3.24],[8.69,1.6],[8.58,1.28],[7.26,1.77],[4.42,2.82],[4.15,2.92],[3.86,2.13],[1.4,3.04],[1.92,4.44],[2.16,5.08]]
core=[[9.49,11.79],[11.79,10.93],[10.22,6.68],[7.91,7.54]]
d=np.array(core[1])-np.array(core[0]); d=d/np.linalg.norm(d)
th=math.atan2(d[1],d[0])
R=np.array([[math.cos(th),math.sin(th)],[-math.sin(th),math.cos(th)]])
def glob(p):
    q=R.T@np.array(p); return [round(float(q[0]),2),round(float(q[1]),2)]
OUT=Polygon(outline); CORE=Polygon(core); FAC=0.30
USABLE=OUT.buffer(-FAC).difference(CORE)

# spaces: id -> (unit, type, [rects(a0,b0,a1,b1)], open_ids)
S={}
def sp(i,u,t,rects,open_=()): S[i]=[u,t,rects,set(open_)]

# public corridor
sp('C',None,'corridor',[(4.66,8.3,9.0,9.83)])
# UNIT 1
sp('b1a',1,'bedroom',[(-2.2,12.6,1.2,17.0)])
sp('b1b',1,'bedroom',[(1.2,12.6,4.66,17.0)])
sp('h1h',1,'corridor',[(0.0,11.4,4.56,12.6)],['h1v'])
sp('s1',1,'storeroom',[(-2.2,11.4,0.0,12.6)])
sp('h1v',1,'corridor',[(3.3,8.3,4.66,11.4)],['h1h'])
sp('ba1',1,'bathroom',[(1.5,8.3,3.3,11.4)])
sp('l1',1,'living',[(-2.2,3.2,1.5,11.4),(1.5,4.2,4.76,8.3)],['k1'])
sp('k1',1,'kitchen',[(4.76,4.2,9.0,8.3)],['l1'])
# UNIT 0
sp('st0',0,'storeroom',[(7.33,9.83,9.0,11.8)])
sp('ba0',0,'bathroom',[(7.33,11.8,9.0,14.6)])
sp('h0',0,'corridor',[(9.0,9.0,11.98,10.6)],['c0'])
sp('st0b',0,'storeroom',[(7.33,14.6,9.0,19.2),(4.66,14.47,7.33,17.0)])
sp('c0',0,'corridor',[(9.0,10.6,10.3,19.2),(10.3,13.4,17.2,14.6)],['h0'])
sp('B0a',0,'bedroom',[(13.4,14.6,17.2,19.2)])
sp('B0b',0,'bedroom',[(10.3,14.6,13.4,19.2)])
sp('B0c',0,'bedroom',[(13.4,9.5,17.2,13.4)])
sp('l0',0,'living',[(10.3,10.6,13.4,13.4),(11.98,9.5,13.4,10.6),(11.98,5.3,17.2,9.5)],['k0'])
sp('k0',0,'kitchen',[(9.0,6.3,11.98,9.0)],['l0'])

def polyL(i):
    return unary_union([box(*r) for r in S[i][2]])
def poly(i):
    return unary_union([Polygon([glob([r[0],r[1]]),glob([r[2],r[1]]),glob([r[2],r[3]]),glob([r[0],r[3]])]) for r in S[i][2]])

# generate walls from adjacency
segs={}  # (rounded key) -> thickness
def add_seg(p,q,t):
    key=tuple(sorted([tuple(np.round(p,3)),tuple(np.round(q,3))]))
    segs[key]=max(segs.get(key,0),t)

ids=list(S)
for ii in range(len(ids)):
    for jj in range(ii+1,len(ids)):
        a,b=ids[ii],ids[jj]
        pa,pb=polyL(a),polyL(b)
        inter=pa.boundary.intersection(pb.boundary)
        if inter.is_empty: continue
        open_= b in S[a][3] or a in S[b][3]
        ua,ub=S[a][0],S[b][0]
        if open_: t=0.0
        elif ua!=ub: t=0.2
        else: t=0.12
        geoms=inter.geoms if hasattr(inter,'geoms') else [inter]
        for g in geoms:
            if g.geom_type=='LineString' and g.length>0.05:
                cs=list(g.coords); add_seg(cs[0],cs[-1],t)
            elif g.geom_type=='MultiLineString':
                for gg in g.geoms:
                    cs=list(gg.coords); add_seg(cs[0],cs[-1],t)

# core walls (offset outward, inner face on core), th .2
# core local a[4.76,7.23] b[9.83,14.37]
corewalls=[([[4.66,8.3],[4.66,17.0]],0.2),
           ([[7.33,9.83],[7.33,14.47]],0.2),
           ([[4.66,14.47],[7.33,14.47]],0.2)]
# core south open to corridor (no wall)

walls=[]
for (p,q),t in segs.items():
    walls.append(( [list(p),list(q)], t))
for pts,t in corewalls: walls.append((pts,t))

# labels at representative interior points (local)
labpts={
 'C':(6.0,9.0),'b1a':(-0.7,14.7),'b1b':(2.9,14.7),'h1h':(2.2,12.0),
 's1':(-1.0,12.0),'h1v':(3.9,9.8),'ba1':(2.4,9.8),'l1':(0.0,6.5),'k1':(6.5,6.0),
 'st0':(8.1,10.8),'st0b':(8.1,17.0),'ba0':(8.1,13.0),
 'h0':(10.5,9.8),'c0':(9.7,12.5),'B0a':(15.2,16.8),'B0b':(11.8,16.8),
 'B0c':(15.2,12.0),'l0':(14.5,8.0),'k0':(10.5,7.5)}

# doors (local) on wall centerlines
doors=[
 (4.66,9.0,1.0,'entrance'),  # unit1 entrance (wall a4.66 corridor west)
 (9.0,9.0,1.0,'entrance'),   # unit0 entrance
 (0.6,12.6,0.8,'room'),(2.8,12.6,0.8,'room'),   # bedrooms from hallH
 (0.0,12.0,0.7,'room'),      # storage1
 (2.4,11.4,0.8,'room'),      # bath1 from hallH
 (3.9,8.3,0.8,'room'),       # hallV -> kitchen1
 (1.5,9.8,0.8,'room'),       # living -> bath1
 (9.0,10.2,0.8,'room'),      # st0 from h0
 (9.0,13.2,0.8,'room'),      # ba0 from c0
 (9.0,16.5,0.8,'room'),      # st0b from c0
 (10.3,16.5,0.8,'room'),     # B0b from c0
 (15.2,14.6,0.8,'room'),(11.8,14.6,0.8,'room'),  # B0a,B0b from branch
 (13.4,12.0,0.8,'room'),     # B0c from l0
 (10.3,12.0,0.8,'room'),     # c0 -> l0
 (11.98,9.8,0.8,'room'),     # h0 -> l0
 (10.5,9.0,0.8,'room'),      # h0 -> k0
 (11.0,10.6,0.8,'room'),     # h0 -> l0
]

walls_g=[{"path":[glob(p) for p in pts],"thickness":t} for pts,t in walls]
labels_g=[{"at":glob(labpts[i]),"type":S[i][1],**({"unit":S[i][0]} if S[i][0] is not None else {})} for i in S]
doors_g=[{"at":glob([x,y]),"width":w,"kind":k} for x,y,w,k in doors]

# check
from shapely.ops import unary_union as uu
wp=[LineString([glob(p) for p in pts]).buffer(t/2.0,cap_style=2) for pts,t in walls if t>0]
wallsu=uu(wp)
free=USABLE.difference(wallsu)
areas={}
for i in S:
    areas[i]=round(poly(i).intersection(free).area,2)
net={}
for i in S:
    u=S[i][0]
    if u is not None: net[u]=net.get(u,0)+areas[i]
print("plate",round(OUT.area,2))
for u in sorted(net): print("unit",u,"net",round(net[u],2))
print("public",areas['C'])
for i in S: print(i,S[i][0],S[i][1],areas[i])
# coverage: free not covered by any room rect
allr=uu([poly(i) for i in S])
unused=free.difference(allr).area
print("unused",round(unused,3),"cov%",round(100*(1-unused/OUT.area),2))
json.dump({"facade":FAC,"walls":walls_g,"labels":labels_g,"doors":doors_g},open("layout_draft.json","w"))
