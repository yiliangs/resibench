import json,sys,zlib,struct,math
import numpy as np
import shapely
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
sys.path.insert(0,'/home/agent/work/tools')
from geo import d,corepolys,L,G
lay=json.load(open(sys.argv[1])); out=sys.argv[2]
O=Polygon([L(p) for p in d['outline']]); f=lay['facade']
def LP(g):
    return shapely.transform(g, lambda a: np.array([L(p) for p in a]))
OG=Polygon(d['outline']); inner=OG.buffer(-f,join_style=2)
WU=unary_union([LineString(w['path']).buffer(max(w['thickness'],0.002)/2,cap_style=2,join_style=2) for w in lay['walls']])
cores=unary_union([p for _,p in corepolys()])
space=inner.difference(WU).difference(cores)
polys=list(space.geoms) if space.geom_type=='MultiPolygon' else [space]
S=25 # px per m
minx,miny,maxx,maxy=-0.5,-0.5,17.5,51
W=int((maxx-minx)*S); H=int((maxy-miny)*S)
img=np.full((H,W,3),255,np.uint8)
xs=(np.arange(W)+0.5)/S+minx; ys=maxy-(np.arange(H)+0.5)/S
X,Y=np.meshgrid(xs,ys)
# convert local grid to global for tests
th=math.radians(9.2);c,s=math.cos(th),math.sin(th)
u=X-0.42; v=Y+2.61; GX=u*c+v*s; GY=-u*s+v*c
def fill(g,col):
    m=shapely.contains_xy(g,GX,GY); img[m]=col
cols={'living':(255,220,150),'kitchen':(255,170,120),'bedroom':(170,210,255),'bathroom':(150,240,240),'corridor':(220,220,220),'storeroom':(200,180,230),'dining':(255,200,200),'balcony':(200,255,200)}
labs=lay['labels']
fill(OG,(60,60,60))
fill(inner,(255,255,255))
for g in polys:
    lb=[l for l in labs if g.contains(Point(l['at']))]
    col=(255,0,255) if not lb else cols[lb[0]['type']]
    if lb and lb[0].get('unit') is None: col=(140,140,140)
    fill(g,col)
fill(cores,(40,40,120))
fill(WU.intersection(inner),(0,0,0))
# unit tint border: draw doors
for dr in lay['doors']:
    gx,gy=dr['at']; P=Point(gx,gy).buffer(dr['width']/2)
    fill(P.intersection(WU.union(OG.difference(inner))),(255,0,0) if dr['kind']=='entrance' else (0,170,0))
def png(a,fn):
    h,w,_=a.shape; raw=b''.join(b'\x00'+a[i].tobytes() for i in range(h))
    def ch(t,dat): return struct.pack('>I',len(dat))+t+dat+struct.pack('>I',zlib.crc32(t+dat)&0xffffffff)
    open(fn,'wb').write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+ch(b'IDAT',zlib.compress(raw,6))+ch(b'IEND',b''))
png(img,out)
