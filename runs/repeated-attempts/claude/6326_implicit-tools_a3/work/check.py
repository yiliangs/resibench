import json,sys,zlib,struct
import numpy as np
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
from geo import D
L=json.load(open('layout.json'))
outl=Polygon(D['outline'])
inner=outl.buffer(-L['facade'],join_style=2)
band=outl.difference(inner)
cores=[Polygon(c['polygon']) for c in D['cores']]
wb=[]
for wl in L['walls']:
  t=max(wl['thickness'],0.002)
  wb.append(LineString(wl['path']).buffer(t/2,cap_style=2,join_style=2))
walls=unary_union(wb)
free=outl.difference(unary_union([band,walls]+cores))
polys=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
units={}
used=set()
for lb in L['labels']:
  p=Point(lb['at']); hit=[i for i,q in enumerate(polys) if q.contains(p)]
  if not hit: print('LABEL NOT IN SPACE',lb); continue
  i=hit[0]
  if i in used: print('DUP LABEL',lb)
  used.add(i)
  a=polys[i].area; u=lb.get('unit','pub')
  units.setdefault(u,[]).append((lb['type'],round(a,1)))
for u,v in sorted(units.items(),key=lambda x:str(x[0])):
  print(u,round(sum(a for _,a in v),1),v)
for i,q in enumerate(polys):
  if i not in used and q.area>0.05: print('unlabelled',round(q.area,2),q.representative_point())
# overlap walls with cores
for c in cores:
  ov=walls.intersection(c).area
  if ov>0.01: print('wall-core overlap',ov)
# door check: door point inside some wall
for d in L['doors']:
  p=Point(d['at'])
  if not any(b.buffer(0.01).contains(p) for b in wb): print('door not in wall',d)
# render
S=25; minx,miny,maxx,maxy=outl.bounds
Wd=int((maxx+1)*S); Ht=int((maxy+1)*S)
img=np.full((Ht,Wd,3),255,np.uint8)
from shapely import contains_xy
xs=(np.arange(Wd)+0.5)/S; ys=(np.arange(Ht)+0.5)/S
X,Y=np.meshgrid(xs,ys)
cols={'living':(255,220,150),'kitchen':(255,160,120),'bedroom':(150,200,255),'bathroom':(150,255,230),'corridor':(220,220,220),'storeroom':(200,180,255)}
for lb in L['labels']:
  p=Point(lb['at'])
  for q in polys:
    if q.contains(p):
      m=contains_xy(q,X,Y); c=cols[lb['type']]
      if 'unit' not in lb: c=(160,160,160)
      img[m]=c
for c in cores: img[contains_xy(c,X,Y)]=(90,90,90)
img[contains_xy(band,X,Y)]=(0,0,0)
img[contains_xy(walls,X,Y)]=(40,40,40)
for d in L['doors']:
  x,y=d['at']; m=(X-x)**2+(Y-y)**2<(d['width']/2)**2
  img[m]=(255,0,0) if d['kind']=='entrance' else (0,180,0)
img=img[::-1]
def png(a,fn):
  h,w,_=a.shape; raw=b''.join(b'\x00'+a[i].tobytes() for i in range(h))
  def ch(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
  open(fn,'wb').write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+ch(b'IDAT',zlib.compress(raw))+ch(b'IEND',b''))
png(img,'plan.png')
