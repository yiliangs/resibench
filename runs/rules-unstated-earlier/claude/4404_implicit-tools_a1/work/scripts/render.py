import json,sys,zlib,struct
sys.path.insert(0,'/home/agent/work')
import numpy as np, shapely
from data import d
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
L=json.load(open('/home/agent/work/layout.json'))
O=Polygon(d['outline']); F=L['facade']
inner=O.buffer(-F,join_style=2)
cores=unary_union([Polygon(c['polygon']) for c in d['cores']])
W=unary_union([LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2) for w in L['walls'] if w['thickness']>0])
free=inner.difference(W).difference(cores)
faces=list(free.geoms)
S=20; Wd,Ht=int(18.5*S),int(49*S)
xs=(np.arange(Wd)+0.5)/S; ys=(Ht-np.arange(Ht)-0.5)/S
X,Y=np.meshgrid(xs,ys)
img=np.full((Ht,Wd,3),255,np.uint8)
img[shapely.contains_xy(O,X,Y)]=(40,40,40)
img[shapely.contains_xy(cores,X,Y)]=(200,0,0)
pal={0:(120,180,255),1:(255,200,120),2:(150,230,150),3:(230,150,230),4:(250,250,120),5:(120,230,230),6:(200,170,140),None:(190,190,190)}
for f in faces:
    lab=[l for l in L['labels'] if f.contains(Point(l['at']))]
    col=pal[lab[0].get('unit')] if lab else (255,0,255)
    if lab and lab[0]['type'] in('bathroom','storeroom'): col=tuple(int(c*0.75) for c in col)
    if lab and lab[0]['type']=='corridor' and lab[0].get('unit') is not None: col=tuple(min(255,int(c*1.15)) for c in col)
    img[shapely.contains_xy(f,X,Y)]=col
for dd in L['doors']:
    x,y=dd['at']; i=int(Ht-y*S); j=int(x*S)
    img[i-3:i+4,j-3:j+4]=(0,0,255) if dd['kind']=='room' else (255,0,0)
raw=b''.join(b'\x00'+img[r].tobytes() for r in range(Ht))
def chunk(t,data): return struct.pack('>I',len(data))+t+data+struct.pack('>I',zlib.crc32(t+data)&0xffffffff)
png=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',Wd,Ht,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw))+chunk(b'IEND',b'')
open('/home/agent/work/scripts/plan.png','wb').write(png)
