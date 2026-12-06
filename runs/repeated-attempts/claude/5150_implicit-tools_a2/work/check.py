import json, math, zlib, struct
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize
import shapely
d=json.loads(open('prompt.md').read().split('```json')[1].split('```')[0])
lay=json.load(open('layout.json'))
P=Polygon(d['outline']); F=lay['facade']
band=P.difference(P.buffer(-F,join_style=2))
walls=[(LineString(w['path']),w['thickness']) for w in lay['walls']]
solids=[band]+[l.buffer(t/2,cap_style=2,join_style=2) for l,t in walls if t>0]
cores=[]
for co in d['cores']:
    pg=co['polygon']
    g=Polygon(pg['exterior'],pg['holes']) if isinstance(pg,dict) else Polygon(pg)
    cores.append(Polygon(g.exterior))
S=unary_union(solids+cores)
free=P.difference(S)
lines=unary_union([free.boundary]+[l for l,t in walls if t==0])
faces=[f for f in polygonize(lines) if free.contains(f.representative_point())]
fl={}
for i,lb in enumerate(lay['labels']):
    for j,f in enumerate(faces):
        if f.contains(Point(lb['at'])): fl[j]=lb
# zero-wall adjacency
import itertools
adj={j:set() for j in fl}
def key(lb): return lb.get('unit','pub')
for a,b in itertools.combinations(fl,2):
    if faces[a].buffer(0.01).intersection(faces[b].buffer(0.01)).area>0.005:
        adj[a].add(b);adj[b].add(a)
for dr in lay['doors']:
    pt=Point(dr['at'])
    # find wall containing
    best=min(walls,key=lambda w:w[0].distance(pt))
    l,t=best
    # direction
    pr=l.project(pt); p1=l.interpolate(max(pr-0.01,0)); p2=l.interpolate(min(pr+0.01,l.length))
    dx,dy=p2.x-p1.x,p2.y-p1.y; n=math.hypot(dx,dy); nx,ny=-dy/n,dx/n
    off=t/2+0.08
    A=Point(pt.x+nx*off,pt.y+ny*off); B=Point(pt.x-nx*off,pt.y-ny*off)
    fa=[j for j in fl if faces[j].contains(A)]; fb=[j for j in fl if faces[j].contains(B)]
    # opening span check: ensure door ends are inside the wall's free span
    ok=True
    for sgn in (-1,1):
        q=l.interpolate(pr+sgn*dr['width']/2)
        qa=Point(q.x+nx*off,q.y+ny*off); qb=Point(q.x-nx*off,q.y-ny*off)
        if not(fa and faces[fa[0]].contains(qa) and fb and faces[fb[0]].contains(qb)): ok=False
    if not fa or not fb: print('door bad',dr, fa, fb); continue
    a,b=fa[0],fb[0]
    la,lb_=fl[a],fl[b]
    print(dr['kind'],key(la),la['type'],'<->',key(lb_),lb_['type'],'' if ok else 'SPAN!')
    adj[a].add(b);adj[b].add(a)
# reachability from public
pub=[j for j in fl if key(fl[j])=='pub']
seen=set(pub); st=list(pub)
while st:
    x=st.pop()
    for y in adj[x]:
        if y not in seen: seen.add(y); st.append(y)
for j in fl:
    if j not in seen: print('UNREACHABLE',fl[j])
# raster
W=800
minx,miny,maxx,maxy=P.bounds; sc=(W-20)/max(maxx-minx,maxy-miny)
H=int((maxy-miny)*sc)+20
xs=(np.arange(W)-10)/sc+minx; ys=maxy-(np.arange(H)-10)/sc
X,Y=np.meshgrid(xs,ys)
img=np.full((H,W,3),255,np.uint8)
cols={'living':(250,200,120),'kitchen':(250,150,100),'bedroom':(140,190,250),'bathroom':(120,230,230),'corridor':(220,220,220),'storeroom':(180,160,140),'balcony':(170,240,150)}
ucol={0:(0,0,0),1:(60,60,60),2:(120,120,120)}
for j,lb in fl.items():
    m=shapely.contains_xy(faces[j],X,Y)
    c=np.array(cols[lb['type']]); 
    if 'unit' not in lb: c=np.array((255,255,100))
    else: c=(c*(0.75+0.12*lb['unit'])).astype(int)
    img[m]=c
for g in [S]:
    m=shapely.contains_xy(g,X,Y); img[m]=(40,40,40)
for co in cores:
    m=shapely.contains_xy(co,X,Y); img[m]=(200,50,50)
for dr in lay['doors']:
    x,y=dr['at']; px=int((x-minx)*sc+10); py=int((maxy-y)*sc+10)
    img[py-3:py+4,px-3:px+4]=(0,200,0) if dr['kind']=='room' else (255,0,255)
def png(fn,a):
    h,w,_=a.shape; raw=b''.join(b'\0'+a[i].tobytes() for i in range(h))
    def ch(t,dat): return struct.pack('>I',len(dat))+t+dat+struct.pack('>I',zlib.crc32(t+dat)&0xffffffff)
    open(fn,'wb').write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+ch(b'IDAT',zlib.compress(raw))+ch(b'IEND',b''))
png('plan.png',img)
