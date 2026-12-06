import json, sys, zlib, struct, math
from geo import *
from shapely.ops import polygonize, unary_union
from shapely.geometry import MultiLineString
import shapely
f=sys.argv[1] if len(sys.argv)>1 else 'layout.json'
Lj=json.load(open(f))
loc = (f=='local.json')
tr = (lambda p:p) if loc else (lambda p:tol(p))
OO=Polygon([tr(tog(tol(p))) if loc else p for p in D['outline']]) if not loc else O
CS=[Polygon([tr(p) if not loc else tol(p) for p in k['polygon']]).buffer(0) for k in D['cores']] if not loc else C
if not loc:
    OO=Polygon(D['outline']); CS=[Polygon(k['polygon']).buffer(0) for k in D['cores']]
fac=Lj['facade']
inner=OO.buffer(-fac,join_style=2)
wp=[];zl=[]
for w in Lj['walls']:
    ls=LineString(w['path'])
    if w['thickness']>0: wp.append(ls.buffer(w['thickness']/2,cap_style=2,join_style=2))
    else: zl.append(ls)
WU=unary_union(wp)
free=inner.difference(unary_union(CS)).difference(WU)
if zl:
    lines=[g.exterior for g in getattr(free,'geoms',[free])]+[i for g in getattr(free,'geoms',[free]) for i in g.interiors]+zl
    pieces=[p for p in polygonize(unary_union(lines)) if free.buffer(1e-6).contains(p.representative_point()) and free.contains(p.representative_point())]
else: pieces=list(getattr(free,'geoms',[free]))
faces=pieces
asg={}
tot={}
for i,l in enumerate(Lj['labels']):
    pt=Point(l['at']); hit=[j for j,fc in enumerate(faces) if fc.contains(pt)]
    if not hit: print('LABEL MISS',l); continue
    j=hit[0]
    if j in asg: print('DUP label face',l,asg[j])
    asg[j]=l
    a=faces[j].area
    print(f"{l['type']:10s} u{l.get('unit','-')} {a:6.2f}  {round(faces[j].minimum_rotated_rectangle.length,1)}")
    if 'unit' in l: tot[l['unit']]=tot.get(l['unit'],0)+a
un=[j for j in range(len(faces)) if j not in asg]
print('unlabelled', [round(faces[j].area,2) for j in un])
prog={p['unit_index']:p['net_area'] for p in D['programme']}
for k in sorted(tot): print('unit',k,round(tot[k],1),'target',prog[k], f"{100*(tot[k]/prog[k]-1):+.1f}%")
# doors: find two faces adjacent across door
for d in Lj['doors']:
    pt=Point(d['at'])
    near=[j for j,fc in enumerate(faces) if fc.distance(pt)<0.25]
    names=[(asg[j]['type'],asg[j].get('unit')) if j in asg else ('?',None) for j in near]
    core=[k['type'] for k,cc in zip(D['cores'],CS) if cc.distance(pt)<0.25]
    if not WU.buffer(0.01).contains(pt): print('door not in wall',d)
    print('door',d['kind'],d['at'],names,core)
# render
S=30
minx,miny,maxx,maxy=OO.bounds
Wd=int((maxx-minx)*S)+20; Ht=int((maxy-miny)*S)+20
import numpy as np
xs=minx+(np.arange(Wd)-10+0.5)/S; ys=maxy-(np.arange(Ht)-10+0.5)/S
X,Y=np.meshgrid(xs,ys)
img=np.full((Ht,Wd,3),255,np.uint8)
def fill(g,col):
    m=shapely.contains_xy(g,X,Y); img[m]=col
fill(OO,(60,60,60))
cols={0:(255,200,200),1:(200,255,200),2:(200,200,255),3:(255,255,180),None:(255,180,255)}
for j,fc in enumerate(faces):
    if j in asg:
        c=cols[asg[j].get('unit')]
        t=asg[j]['type']; 
        if t=='corridor': c=tuple(int(v*0.85) for v in c)
        if t=='bathroom': c=tuple(int(v*0.7) for v in c)
        fill(fc,c)
    else: fill(fc,(255,255,255))
for cc in CS: fill(cc,(255,140,0))
for d in Lj['doors']:
    fill(Point(d['at']).buffer(d['width']/2),(255,0,0) if d['kind']=='entrance' else (0,160,255))
for l in Lj['labels']: fill(Point(l['at']).buffer(0.12),(0,0,0))
def png(fn,a):
    h,w,_=a.shape; raw=b''.join(b'\x00'+a[i].tobytes() for i in range(h))
    def ch(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
    open(fn,'wb').write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+ch(b'IDAT',zlib.compress(raw))+ch(b'IEND',b''))
png(f.replace('.json','.png'),img)
for j in un: print('U', round(faces[j].area,2), [round(c,2) for c in faces[j].centroid.coords[0]])
pt=Point(11.2,7.2)
for j,fc in enumerate(faces):
    if fc.distance(pt)<0.25: print('near',j,round(fc.area,2),fc.bounds, j in asg)
