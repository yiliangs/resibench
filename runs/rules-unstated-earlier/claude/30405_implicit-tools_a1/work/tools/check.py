import json,math,sys,zlib,struct
import numpy as np
import shapely
from shapely.geometry import Polygon,LineString,Point,MultiPolygon
from shapely.ops import unary_union,polygonize
d=json.loads(open('/home/agent/work/prompt.md').read().split('```json')[1].split('```')[0])
L=json.load(open(sys.argv[1]))
outline=Polygon(d['outline'])
fac=L['facade']
inner=outline.buffer(-fac,join_style=2)
cores=[Polygon(c['polygon']) for c in d['cores']]
wl=[];zl=[]
for w in L['walls']:
    ls=LineString(w['path'])
    if w['thickness']>0: wl.append(ls.buffer(w['thickness']/2,cap_style=2,join_style=2))
    else: zl.append(ls)
walls=unary_union(wl)
free=inner.difference(walls).difference(unary_union(cores))
# split by zero walls
if zl:
    bnd=unary_union([free.boundary]+zl)
    faces=[f for f in polygonize(bnd) if free.contains(f.representative_point())]
else:
    faces=list(free.geoms) if hasattr(free,'geoms') else [free]
faces=[f for f in faces if f.area>0.05]
res=[]
for lab in L['labels']:
    p=Point(lab['at'])
    hit=[i for i,f in enumerate(faces) if f.contains(p)]
    res.append(hit[0] if hit else None)
units={}
for lab,h in zip(L['labels'],res):
    a=faces[h].area if h is not None else 0
    u=lab.get('unit','pub')
    units.setdefault(u,[]).append((lab['type'],round(a,1),h))
    # min width approx
for u in sorted(units,key=str):
    tot=sum(a for t,a,h in units[u] if t!='balcony')
    print(u,round(tot,1),units[u])
used=set(h for h in res if h is not None)
for i,f in enumerate(faces):
    if i not in used: print('UNLABELLED face',i,round(f.area,2),f.representative_point())
from collections import Counter
for h,c in Counter(res).items():
    if c>1: print('DUP label face',h)
# doors: check in wall
for dr in L['doors']:
    p=Point(dr['at'])
    if not walls.buffer(0.01).contains(p): print('door not in wall',dr)
# door connectivity: find faces on both sides
def face_of(pt):
    for i,f in enumerate(faces):
        if f.contains(Point(pt)): return i
    return None
lab_of={h:(l['type'],l.get('unit','pub')) for l,h in zip(L['labels'],res)}
edges=[]
for dr in L['doors']:
    p=Point(dr['at'])
    near=[i for i,f in enumerate(faces) if f.distance(p)<0.25]
    edges.append(near)
    if len(near)!=2: print('door touches',[lab_of.get(i) for i in near],dr)
# zero walls connect faces
import itertools
adj={i:set() for i in range(len(faces))}
for e in edges:
    for a,b in itertools.combinations(e,2): adj[a].add(b);adj[b].add(a)
for z in zl:
    for i,j in itertools.combinations(range(len(faces)),2):
        if faces[i].intersection(faces[j]).length>0.3 if faces[i].distance(faces[j])<1e-6 else False:
            adj[i].add(j);adj[j].add(i)
pub=[h for h in res if h is not None and lab_of[h][1]=='pub']
seen=set(pub);st=list(pub)
# staircase touches pub corridors: assume yes
while st:
    x=st.pop()
    for y in adj[x]:
        if y not in seen: seen.add(y);st.append(y)
for h in used:
    if h not in seen: print('UNREACHABLE',lab_of[h])
json.dump({'faces':[list(f.exterior.coords) for f in faces],'lab':[lab_of.get(i) for i in range(len(faces))]},open('/tmp/faces.json','w'))
# render PNG
S=25
minx,miny,maxx,maxy=3.5,-7.8,44,7.5
W=int((maxx-minx)*S);H=int((maxy-miny)*S)
xs=minx+np.arange(W)/S; ys=maxy-np.arange(H)/S
XR,YR=np.meshgrid(xs,ys)
th=math.radians(37.3);c_=math.cos(th);s_=math.sin(th)
X=XR*c_-YR*s_;Y=XR*s_+YR*c_
# grid lines every 1m

img=np.full((H,W,3),255,np.uint8)
cols={'living':(255,220,150),'kitchen':(255,160,120),'bedroom':(170,210,255),'bathroom':(150,240,240),'corridor':(220,220,220),'storeroom':(200,180,160),'dining':(255,200,200),'balcony':(200,255,200)}
for i,f in enumerate(faces):
    t=lab_of.get(i)
    c=cols.get(t[0],(255,0,255)) if t else (255,0,0)
    if t and t[1]=='pub': c=(120,120,120)
    if t and t[1]!='pub':
        k=t[1]*30; c=tuple(max(0,min(255,v-k)) for v in c)
    m=shapely.contains_xy(f,X,Y); img[m]=c
for cp in cores:
    m=shapely.contains_xy(cp,X,Y); img[m]=(60,60,60)
m=shapely.contains_xy(outline.difference(free),X,Y)&~np.any([shapely.contains_xy(c,X,Y) for c in cores],axis=0); img[m]=(0,0,0)
for dr in L['doors']:
    m=(X-dr['at'][0])**2+(Y-dr['at'][1])**2<(dr['width']/2)**2
    img[m&(img.sum(2)==0)]=(255,0,0) if dr['kind']=='entrance' else (0,180,0)
def png(a,fn):
    h,w,_=a.shape
    raw=b''.join(b'\x00'+a[r].tobytes() for r in range(h))
    def ch(t,dd): return struct.pack('>I',len(dd))+t+dd+struct.pack('>I',zlib.crc32(t+dd)&0xffffffff)
    open(fn,'wb').write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+ch(b'IDAT',zlib.compress(raw))+ch(b'IEND',b''))
img[(np.abs(XR-np.round(XR))<0.02)&(img.sum(2)==765)]=(230,230,230)
png(img,'/home/agent/work/tools/plan.png')
