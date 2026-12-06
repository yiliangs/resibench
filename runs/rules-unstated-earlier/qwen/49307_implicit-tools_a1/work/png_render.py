import json, zlib, struct
import numpy as np
import shapely
from shapely.ops import unary_union
from shapely.geometry import Polygon
from geom import *
from eval import build, wall_buffer

layout=json.load(open('layout.json'))
facade_band,wbufs,polys,solids=build(layout)
cores_solid=unary_union([Polygon(c.exterior.coords) for c in CORES])
wall_union=unary_union([wall_buffer(w) for w in layout['walls'] if w['thickness']>0])
zero_union=unary_union([wall_buffer(w) for w in layout['walls'] if w['thickness']<=0])

# label colors
unit_col={0:(255,230,200),1:(200,230,255),2:(210,255,210),3:(255,210,240)}
type_dark={'living':(255,140,0),'bedroom':(0,120,255),'kitchen':(0,170,0),'bathroom':(150,0,200),'storeroom':(120,120,0),'corridor':(90,90,90)}
pkey={}
from shapely.geometry import Point
from shapely import STRtree
tree=STRtree(polys)
for lab in layout['labels']:
    pt=Point(lab['at'])
    for i in tree.query(pt):
        if polys[i].covers(pt): pkey[i]=(lab['type'],lab.get('unit'))

W,H=1150,430
smin,smax,tmin,tmax=-2,44,-2,16
ss=np.linspace(smin,smax,W); tt=np.linspace(tmax,tmin,H)
S,T=np.meshgrid(ss,tt)
# frame->xy vectorized
uO=float(u@O)
X=(uO+S)*u[0]+(c0+T)*n[0]
Y=(uO+S)*u[1]+(c0+T)*n[1]
img=np.full((H,W,3),255,np.uint8)
def mask(g): return shapely.contains_xy(g,X,Y)
# free spaces colored by unit
for i,p in enumerate(polys):
    m=mask(p)
    typ,unit=pkey.get(i,('unused',None))
    if unit is not None:
        base=np.array(unit_col[unit],float)
        dk=np.array(type_dark.get(typ,(0,0,0)),float)
        col=(base*0.55+dk*0.45).astype(np.uint8)
    else:
        col=np.array((180,180,180),np.uint8)
    img[m]=col
img[mask(facade_band)]=(210,210,210)
img[mask(cores_solid)]=(150,150,150)
img[mask(wall_union)]=(40,40,40)
img[mask(zero_union)]=(0,150,255)
# outline
ol=shapely.boundary(OUTLINE)
img[mask(ol.buffer(0.05))]=(0,0,0)
# doors
for d in layout['doors']:
    s,t=to_frame(d['at'])
    px=int((s-smin)/(smax-smin)*W); py=int((tmax-t)/(tmax-tmin)*H)
    img[max(0,py-2):py+3,max(0,px-2):px+3]=(255,165,0)

def png(path,img):
    H,W,_=img.shape
    raw=b''.join(b'\x00'+img[y].tobytes() for y in range(H))
    def chunk(typ,data):
        c=struct.pack('>I',len(data))+typ+data
        return c+struct.pack('>I',zlib.crc32(typ+data)&0xffffffff)
    sig=b'\x89PNG\r\n\x1a\n'
    ihdr=struct.pack('>IIBBBBB',W,H,8,2,0,0,0)
    open(path,'wb').write(sig+chunk(b'IHDR',ihdr)+chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b''))
png('view.png',img)
print('wrote view.png',W,H)
