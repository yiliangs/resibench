import sys, json, math, zlib, struct; sys.path.insert(0,'/home/agent/work/s')
import numpy as np, shapely
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
from inp import D
L=json.load(open('/home/agent/work/layout.json'))
O=Polygon(D['outline']); f=L['facade']
inner=O.buffer(-f,join_style='mitre')
band=O.difference(inner)
cores=[]
for c in D['cores']:
    P=c['polygon']
    cores.append(Polygon(P['exterior'],P['holes']) if isinstance(P,dict) else Polygon(P))
coreU=unary_union([Polygon(c.exterior) for c in cores])
wp=[]
for w in L['walls']:
    t=w['thickness']
    if t==0: continue
    wp.append(LineString(w['path']).buffer(t/2,cap_style='flat',join_style='mitre'))
WU=unary_union(wp)
free=inner.difference(WU).difference(coreU)
# zero-thickness splits
zl=[LineString(w['path']) for w in L['walls'] if w['thickness']==0]
if zl:
    cut=unary_union([z.buffer(0.001,cap_style='flat') for z in zl])
    free=free.difference(cut)
comps=[g for g in getattr(free,'geoms',[free]) if g.area>0.01]
res={}
lab_of={}
for i,g in enumerate(comps):
    ls=[l for l in L['labels'] if g.contains(Point(l['at']))]
    if len(ls)!=1: print('comp',i,'area %.2f'%g.area,'labels',len(ls),[l['type'] for l in ls], g.representative_point())
    if ls: lab_of[i]=ls[0]
for l in L['labels']:
    if not any(g.contains(Point(l['at'])) for g in comps): print('label not in space',l)
units={}
for i,l in lab_of.items():
    u=l.get('unit','pub'); units.setdefault(u,[]).append((l['type'],round(comps[i].area,1)))
for u,v in sorted(units.items(),key=lambda x:str(x[0])):
    print(u, round(sum(a for _,a in v),1), v)
# doors
def which(pt):
    for i,g in enumerate(comps):
        if g.distance(pt)<0.02 and i in lab_of: return i
for d in L['doors']:
    p=Point(d['at'])
    # find wall containing
    best=None
    for w in L['walls']:
        ls=LineString(w['path']); dd=ls.distance(p)
        if dd<=w['thickness']/2+1e-3 and (best is None or dd<best[0]): best=(dd,w,ls)
    if not best: print('door not in wall',d); continue
    dd,w,ls=best
    s=ls.project(p); a=ls.interpolate(s-0.05); b=ls.interpolate(s+0.05)
    vx,vy=b.x-a.x,b.y-a.y; n=math.hypot(vx,vy); nx,ny=-vy/n,vx/n
    off=w['thickness']/2+0.05
    p1=Point(p.x+nx*off,p.y+ny*off); p2=Point(p.x-nx*off,p.y-ny*off)
    s1=which(p1); s2=which(p2)
    # check width fits
    ok=True
    for side in (p1,p2):
        for e in (-d['width']/2,d['width']/2):
            q=Point(side.x+vx/n*e, side.y+vy/n*e)
            if which(q)!=which(side): ok=False
    print('door',d['kind'],d['width'],[lab_of[s1].get('unit','pub') if s1 is not None else None, lab_of[s1]['type'] if s1 is not None else None],[lab_of[s2].get('unit','pub') if s2 is not None else None, lab_of[s2]['type'] if s2 is not None else None],'' if ok else 'WIDTH-PROBLEM')
# unit spaces touching core
for i,l in lab_of.items():
    if 'unit' in l and comps[i].buffer(0.01).intersects(coreU): print('UNIT TOUCHES CORE',l)
# touching other unit without wall
# render
xs,ys=O.exterior.xy; x0,x1,y0,y1=min(xs),max(xs),min(ys),max(ys)
R=30; Wd=int((x1-x0)*R)+1; Hd=int((y1-y0)*R)+1
gx,gy=np.meshgrid(np.arange(Wd)/R+x0, y1-np.arange(Hd)/R)
img=np.full((Hd,Wd,3),255,np.uint8)
pal={'living':(250,200,120),'kitchen':(250,150,90),'bedroom':(130,190,250),'bathroom':(120,230,220),'corridor':(220,220,160),'storeroom':(200,160,220),'dining':(240,180,150),'balcony':(180,240,180)}
for i,g in enumerate(comps):
    m=shapely.contains_xy(g,gx,gy)
    if i in lab_of:
        l=lab_of[i]; col=pal[l['type']]
        if 'unit' not in l: col=(200,200,200)
        else: col=tuple(int(c*(0.75+0.08*l['unit'])) for c in col)
    else: col=(255,0,0)
    img[m]=col
img[shapely.contains_xy(band,gx,gy)]=(40,40,40)
if wp: img[shapely.contains_xy(WU,gx,gy)]=(60,60,60)
img[shapely.contains_xy(coreU,gx,gy)]=(0,0,120)
for d in L['doors']:
    m=(gx-d['at'][0])**2+(gy-d['at'][1])**2<(d['width']/2)**2
    img[m]=(0,200,0) if d['kind']=='room' else (255,0,255)
for l in L['labels']:
    m=(gx-l['at'][0])**2+(gy-l['at'][1])**2<0.02
    img[m]=(0,0,0)
def png(a,fn):
    h,w,_=a.shape; raw=b''.join(b'\x00'+a[i].tobytes() for i in range(h))
    def ch(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
    open(fn,'wb').write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+ch(b'IDAT',zlib.compress(raw))+ch(b'IEND',b''))
png(img,'/home/agent/work/s/plan.png')
