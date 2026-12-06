import json,zlib,struct,numpy as np,shapely
from shapely import affinity
exec(open('/home/agent/work/tools/sim.py').read())
o=json.load(open('/home/agent/work/layout.json'))
gw=[{'p':w['path'],'t':w['thickness']} for w in o['walls']]
gl=[{'at':l['at'],'type':l['type'],'unit':l.get('unit')} for l in o['labels']]
polys,sp,ua=analyze(gw,gl,[],glob=True,verbose=False)
P,C,inner,ws,_=build(gw,gl,[],glob=True)
S=25
def loc(g): 
    g=affinity.translate(g,-O[0],-O[1]); g=affinity.rotate(g,33.7,origin=(0,0)); return affinity.translate(g,1,3)
W_,H_=int(60*S),int(17*S)
xs=(np.arange(W_)+0.5)/S; ys=(H_-np.arange(H_)-0.5)/S
X,Y=np.meshgrid(xs,ys)
img=np.full((H_,W_,3),255,np.uint8)
pal=[(230,120,120),(120,200,120),(120,120,230),(220,200,90),(200,120,220),(90,200,210),(240,160,80),(160,160,100),(150,210,160)]
shade={'living':1.0,'bedroom':0.85,'kitchen':0.7,'bathroom':0.55,'corridor':0.45,'balcony':0.3,'storeroom':0.5,'dining':0.9}
def fill(g,c):
    m=shapely.contains_xy(g,X,Y); img[m]=c
fill(loc(P),(40,40,40))
fill(loc(inner),(255,255,255))
for p,s in zip(polys,sp):
    if s is None: fill(loc(p),(255,0,255)); continue
    base=pal[s[1]] if s[1] is not None else (200,200,200)
    f=shade[s[0]]; fill(loc(p),tuple(int(255-(255-b)*f) for b in base))
for g in ws: fill(loc(g),(0,0,0))
for c in C: fill(loc(c),(120,120,120))
for d in o['doors']:
    q=loc(Point(d['at'])).buffer(d['width']/2)
    fill(q,(255,0,0) if d['kind']=='entrance' else (0,170,0))
def png(a,fn):
    raw=b''.join(b'\x00'+a[i].tobytes() for i in range(a.shape[0]))
    ch=lambda t,d:struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
    open(fn,'wb').write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',a.shape[1],a.shape[0],8,2,0,0,0))+ch(b'IDAT',zlib.compress(raw))+ch(b'IEND',b''))
png(img,'/home/agent/work/plot.png')
