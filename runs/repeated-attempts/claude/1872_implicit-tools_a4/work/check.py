import json, sys, zlib, struct, numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
import shapely
d=json.load(open('inp.json')); o=json.load(open(sys.argv[1] if len(sys.argv)>1 else 'layout.json'))
OL=Polygon(d['outline']); f=o['facade']
inner=OL.buffer(-f,join_style=2)
cores=[Polygon(k['polygon']) for k in d['cores']]
wl=[]
for w in o['walls']:
    t=max(w['thickness'],0.002)
    wl.append(LineString(w['path']).buffer(t/2,cap_style=2,join_style=2))
WU=unary_union(wl)
free=inner.difference(WU).difference(unary_union(cores))
parts=list(free.geoms) if hasattr(free,'geoms') else [free]
rooms={}
for lab in o['labels']:
    p=Point(lab['at']); hit=[i for i,g in enumerate(parts) if g.contains(p)]
    if not hit: print('LABEL NOT IN SPACE',lab); continue
    i=hit[0]
    if i in rooms: print('DUP LABEL',lab, rooms[i])
    rooms[i]=lab
unl=[(i,round(g.area,2)) for i,g in enumerate(parts) if i not in rooms and g.area>0.05]
print('unlabelled spaces >0.05:',unl)
ua={}
for i,lab in rooms.items():
    a=parts[i].area; u=lab.get('unit','pub'); ua[u]=ua.get(u,0)+a
    print(u,lab['type'],round(a,2), 'bbox',[round(x,1) for x in parts[i].bounds])
prog={p['unit_index']:p['net_area'] for p in d['programme']}
for u in sorted(ua,key=str): print('UNIT',u,round(ua[u],1),'target',prog.get(u))
# core touch
CU=unary_union(cores)
for i,lab in rooms.items():
    if parts[i].distance(CU)<0.01: print('TOUCHES CORE',lab)
# doors
for dd in o['doors']:
    p=Point(dd['at'])
    if not WU.buffer(1e-3).contains(p) and not OL.difference(inner).contains(p): print('DOOR NOT IN WALL',dd)
    near=[rooms.get(i,{'type':'?'}) for i,g in enumerate(parts) if g.distance(p)<0.3]
    print('door',dd['kind'],dd['at'],[ (n.get('type'),n.get('unit')) for n in near])
# render
S=20; minx,miny,maxx,maxy=OL.bounds; W=int((maxx-minx)*S)+1; H=int((maxy-miny)*S)+1
xs=minx+np.arange(W)/S; ys=maxy-np.arange(H)/S; X,Y=np.meshgrid(xs,ys)
img=np.full((H,W,3),255,np.uint8)
img[shapely.contains_xy(OL,X,Y)]=(60,60,60)
pal={0:(230,120,120),1:(120,200,120),2:(120,140,230),3:(230,200,90),4:(200,120,220),5:(90,200,210),'pub':(250,250,250)}
for i,g in enumerate(parts):
    m=shapely.contains_xy(g,X,Y)
    if i in rooms:
        lab=rooms[i]; col=np.array(pal[lab.get('unit','pub')])
        sh={'living':1.0,'kitchen':0.85,'bedroom':0.7,'bathroom':0.5,'corridor':1.15,'storeroom':0.4,'dining':0.9}[lab['type']]
        img[m]=np.clip(col*sh,0,255).astype(np.uint8)
    else: img[m]=(255,0,0)
for cc in cores: img[shapely.contains_xy(cc,X,Y)]=(0,0,0)
for dd in o['doors']:
    x,y=dd['at']; j=int((x-minx)*S); i=int((maxy-y)*S); img[max(i-3,0):i+4,max(j-3,0):j+4]=(255,255,0)
def png(a,fn):
    h,w,_=a.shape; raw=b''.join(b'\x00'+a[r].tobytes() for r in range(h))
    def ch(t,dat): return struct.pack('>I',len(dat))+t+dat+struct.pack('>I',zlib.crc32(t+dat)&0xffffffff)
    open(fn,'wb').write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+ch(b'IDAT',zlib.compress(raw))+ch(b'IEND',b''))
png(img,'plan.png')
print('SMALL', [(round(g.area,4),[round(x,2) for x in g.centroid.coords[0]]) for i,g in enumerate(parts) if i not in rooms])
band=OL.difference(inner)
for i,lab in rooms.items():
    if lab['type'] in ('living','bedroom','kitchen'):
        L=parts[i].intersection(band.buffer(0.01)).length
        fr=parts[i].buffer(0.01).intersection(band).area/0.01
        if fr<1.5: print('FACADE LEN',lab['unit'],lab['type'],round(fr,2))
# door span check
for dd in o['doors']:
    p=Point(dd['at']); best=None
    for w in o['walls']:
        ls=LineString(w['path'])
        if ls.distance(p)<max(w['thickness'],0.02)/2+0.01: best=w; break
    ls=LineString(best['path']); pr=ls.project(p)
    a=ls.interpolate(pr-dd['width']/2); b=ls.interpolate(pr+dd['width']/2)
    seg=LineString([a,b])
    # sample points either side
    import numpy as np
    for t in np.linspace(0.05,0.95,7):
        q=seg.interpolate(t,normalized=True)
        if not WU.buffer(0.001).contains(q) and not band.contains(q): print('DOOR OFF WALL',dd)
