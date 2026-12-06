import json,sys,zlib,struct,numpy as np, shapely
from ev import O,CORES,evaluate
L=json.load(open(sys.argv[1])); polys,lab,_=evaluate(L,verbose=False)
s=20; W,H=int(17.5*s),int(58.5*s)
xs=(np.arange(W)+0.5)/s; ys=58.2-(np.arange(H)+0.5)/s
X,Y=np.meshgrid(xs,ys)
img=np.full((H,W,3),255,np.uint8)
img[shapely.contains_xy(O,X,Y)]=(60,60,60)
ucol=[(255,150,150),(150,230,150),(150,150,255),(255,230,120),(120,230,230),(230,150,230),(200,200,200)]
tf={'living':1.0,'kitchen':0.85,'bedroom':0.7,'bathroom':0.5,'corridor':0.35,'balcony':0.2,'storeroom':0.6,'dining':0.9}
for i,p in enumerate(polys):
    l=L['labels'][lab[i]] if i in lab else None
    m=shapely.contains_xy(p,X,Y)
    if l is None: img[m]=(255,0,0); continue
    u=l.get('unit',6); f=tf[l['type']]
    c=np.array(ucol[u])*f+np.array([255,255,255])*(1-f)*0.3
    img[m]=np.clip(c,0,255).astype(np.uint8)
for c in CORES: img[shapely.contains_xy(c,X,Y)]=(0,0,0)
for d in L['doors']:
    x,y=d['at']; cx,cy=int(x*s),int((58.2-y)*s)
    img[max(cy-3,0):cy+3,max(cx-3,0):cx+3]=(255,0,0) if d['kind']=='entrance' else (0,0,255)
raw=b''.join(b'\x00'+img[r].tobytes() for r in range(H))
def ch(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
open(sys.argv[2],'wb').write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',W,H,8,2,0,0,0))+ch(b'IDAT',zlib.compress(raw))+ch(b'IEND',b''))
