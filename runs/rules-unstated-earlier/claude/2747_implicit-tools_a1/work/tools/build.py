import json,math,sys
sys.path.insert(0,'/home/agent/work/tools')
from shapely.geometry import Polygon,LineString,Point,box
from shapely.ops import unary_union
from shapely import affinity
import numpy as np, shapely
from png import write_png
d=json.load(open('/home/agent/work/input.json'))
TH=28.4
def tog(p):  # local -> global
    t=math.radians(TH); c,s=math.cos(t),math.sin(t)
    return [round(p[0]*c-p[1]*s,2), round(p[0]*s+p[1]*c,2)]
def tol(p):
    t=math.radians(-TH); c,s=math.cos(t),math.sin(t)
    return (p[0]*c-p[1]*s, p[0]*s+p[1]*c)
outline_g=Polygon(d['outline'])
cores_g=[(k['type'],Polygon(k['polygon'])) for k in d['cores']]
cores_l=[(t,Polygon([tol(p) for p in P.exterior.coords])) for t,P in cores_g]
FAC=0.3
W=[];L=[];D=[]
def wall(pts,t=0.12): W.append(([tuple(p) for p in pts],t))
def lab(x,y,ty,u=None): L.append(((x,y),ty,u))
def door(x,y,w=0.8,kind='room'): D.append(((x,y),w,kind))
exec(open('/home/agent/work/tools/layout.py').read())
# core rings
stair=[P for t,P in cores_l if t=='staircase'][0]
elev=[P for t,P in cores_l if t=='elevator'][0]
union=unary_union([stair,elev]+EXTRA_PUBLIC)
ring=union.buffer(0.115,join_style=2)
wall(list(ring.exterior.coords),0.25)
# shaft rings unless embedded
wall_geom_l=unary_union([LineString(p).buffer(t/2,cap_style=2,join_style=2) for p,t in W if t>0])
for t,P in cores_l:
    if t!='shaft': continue
    if wall_geom_l.contains(P.buffer(0.01)): continue
    if P.intersects(ring): pass
    r=P.buffer(0.05,join_style=2)
    wall(list(r.exterior.coords),0.1)
# output global
out={"facade":FAC,"walls":[{"path":[tog(p) for p in pts],"thickness":t} for pts,t in W],
     "labels":[dict(at=tog(p),type=ty,**({"unit":u} if u is not None else {})) for p,ty,u in L],
     "doors":[{"at":tog(p),"width":w,"kind":k} for p,w,k in D]}
json.dump(out,open('/home/agent/work/layout.json','w'))
# ---- check in global coords
band=outline_g.difference(outline_g.buffer(-FAC,join_style=2))
walls=[LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2) for w in out['walls'] if w['thickness']>0]
zero=[LineString(w['path']) for w in out['walls'] if w['thickness']==0]
solid=unary_union(walls+[band]+[P for t,P in cores_g])
free=outline_g.difference(solid)
# split by zero-thickness lines
from shapely.ops import split
if zero:
    free=free.difference(unary_union(zero).buffer(0.0005,cap_style=2))
if False:
    zl=unary_union(zero)
    pieces=[]
    for g in getattr(free,'geoms',[free]):
        try: pieces+=list(split(g,zl).geoms)
        except Exception as e: pieces.append(g)
else: pieces=list(getattr(free,'geoms',[free]))
spaces=[]
used=set()
for i,(lp,ty,u) in enumerate(L):
    pg=Point(tog(lp))
    hit=[j for j,g in enumerate(pieces) if g.contains(pg)]
    if not hit: print("LABEL NOT IN SPACE",lp,ty,u); continue
    j=hit[0]
    if j in used: print("DUP LABEL",lp,ty,u)
    used.add(j); spaces.append((ty,u,pieces[j],lp))
unl=[g for j,g in enumerate(pieces) if j not in used and g.area>0.3]
for g in unl: print("unlabelled space area %.2f at"%g.area, [round(v,2) for v in tol(g.representative_point().coords[0])])
from collections import defaultdict
ua=defaultdict(float)
for ty,u,g,lp in spaces:
    ua[u]+=g.area
    print("%-10s u%s %6.2f"%(ty,u,g.area), [round(v,1) for v in lp])
for p in d['programme']:
    print("unit",p['unit_index'],p['rooms'],"target",p['net_area'],"got %.1f"%ua[p['unit_index']])
# core touching check
for t,P in cores_g:
    for ty,u,g,lp in spaces:
        if u is not None and g.distance(P)<0.01: print("CORE TOUCH",t,ty,u,lp)
# doors: check wall at door
for (p,w,k) in D:
    gp=Point(tog(p))
    if not unary_union(walls).buffer(0.001).contains(gp): print("DOOR NOT IN WALL",p)
# render local
S=25
minx,maxx,miny,maxy=13.4,29.4,-9.8,29.4
Wd=int((maxx-minx)*S); Ht=int((maxy-miny)*S)
xs=minx+(np.arange(Wd)+0.5)/S; ys=maxy-(np.arange(Ht)+0.5)/S
X,Y=np.meshgrid(xs,ys)
t=math.radians(TH); c,s=math.cos(t),math.sin(t)
GX=X*c-Y*s; GY=X*s+Y*c
img=np.full((Ht,Wd,3),255,np.uint8)
pal={'living':(255,220,150),'kitchen':(255,160,120),'bedroom':(170,210,255),'bathroom':(150,240,240),'corridor':(230,230,200),'storeroom':(200,200,200),'balcony':(200,255,200)}
for ty,u,g,lp in spaces:
    m=shapely.contains_xy(g,GX,GY)
    col=pal[ty] if u is not None else (255,255,120)
    if u is not None:
        k=(u*37)%60; col=tuple(max(0,cc-k) for cc in col)
    img[m]=col
m=shapely.contains_xy(solid,GX,GY); img[m]=(60,60,60)
for t2,P in cores_g:
    m=shapely.contains_xy(P,GX,GY); img[m]=(200,0,0) if t2=='shaft' else ((120,0,160) if t2=='staircase' else (0,120,0))
for (p,w,k) in D:
    m=(X-p[0])**2+(Y-p[1])**2<(w/2)**2
    img[m&shapely.contains_xy(unary_union(walls),GX,GY)]=(0,200,0) if k=='entrance' else (255,0,255)
# grid lines every 1m
for gx in range(14,30):
    i=int((gx-minx)*S); img[:,i]=np.minimum(img[:,i],(220,220,255))
for gy in range(-9,30):
    j=int((maxy-gy)*S); img[j,:]=np.minimum(img[j,:],(220,220,255))
write_png('/home/agent/work/plan.png',img.tolist())
# connectivity
import itertools
wallsU=unary_union(walls)
idx={}
nodes=[(ty,u,g) for ty,u,g,lp in spaces]
adj=defaultdict(set)
for k,(p,w,kind) in enumerate(D):
    gp=Point(tog(p))
    near=[j for j,(ty,u,g) in enumerate(nodes) if g.distance(gp)<0.2]
    stairnear=any(P.distance(gp)<0.2 for t,P in cores_g if t=='staircase')
    names=[(nodes[j][0],nodes[j][1]) for j in near]+(['STAIR'] if stairnear else [])
    if len(names)!=2: print("door",p,kind,"touches",names)
    for a in near:
        for b in near:
            if a!=b: adj[a].add(b)
    if stairnear or kind=='entrance':
        for a in near: adj[a].add('S'); adj['S'].add(a)
zl=unary_union(zero)
for a,b in itertools.combinations(range(len(nodes)),2):
    ga,gb=nodes[a][2],nodes[b][2]
    if ga.distance(gb)<0.01 and ga.buffer(0.005).intersection(gb.buffer(0.005)).area>0.002:
        adj[a].add(b); adj[b].add(a)
# public corridors connect to stair if touching
for j,(ty,u,g) in enumerate(nodes):
    if u is None: adj[j].add('S'); adj['S'].add(j)
seen={'S'}; st=['S']
while st:
    x=st.pop()
    for y in adj[x]:
        if y not in seen: seen.add(y); st.append(y)
for j,(ty,u,g) in enumerate(nodes):
    if j not in seen: print("UNREACHABLE",ty,u)
# entrance count per unit
for ty,u,g,lp in spaces:
    if ty in('living','bedroom') and g.distance(band)>0.01: print("NO WINDOW",ty,u,lp)
    mrr=g.minimum_rotated_rectangle
