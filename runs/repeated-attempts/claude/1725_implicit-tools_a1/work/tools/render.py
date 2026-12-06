import json,sys,numpy as np; sys.path.insert(0,'tools')
from png import write_png
from emu import *
L=json.load(open(sys.argv[1])); outp=sys.argv[2] if len(sys.argv)>2 else 'layout.png'
S=24; U0,V0=-2,3.5; W=53; H=23
xs=U0+(np.arange(W*S)+0.5)/S; ys=V0+H-(np.arange(H*S)+0.5)/S
X,Y=np.meshgrid(xs,ys)
img=np.full((H*S,W*S,3),255,np.uint8)
def fill(poly,col):
    m=shapely.contains_xy(poly,X,Y); img[m]=col
fill(OUT,(120,120,120))
res,unl,polys=assign(L)
ucol=[(255,200,200),(200,255,200),(200,200,255),(255,240,170),(230,190,255),(170,240,240)]
tcol={'bathroom':0.75,'storeroom':0.85,'corridor':0.93,'kitchen':0.9}
for lab,hit,pg in res:
    if pg is None: continue
    if 'unit' in lab:
        c=np.array(ucol[lab['unit']])*tcol.get(lab['type'],1.0)
    else: c=(255,255,255)
    fill(pg,tuple(int(x) for x in c))
for pg in unl: fill(pg,(255,0,255))
for t,c in CORES: fill(c,{'staircase':(200,80,80),'elevator':(80,80,200),'shaft':(0,0,0)}[t])
for dd in L['doors']:
    fill(Point(dd['at']).buffer(dd['width']/2),(255,140,0) if dd['kind']=='room' else (0,160,0))
for lab in L['labels']:
    fill(Point(lab['at']).buffer(0.12),(0,0,0))
for i in range(W+1):
    u=U0+i
    if u%5==0: img[::3,min(i*S,W*S-1)]=(0,0,0)
for j in range(H+1):
    v=V0+j
    if v%5==0: img[min(H*S-1,int(H*S-j*S)),::3]=(0,0,0)
write_png(outp,img)
