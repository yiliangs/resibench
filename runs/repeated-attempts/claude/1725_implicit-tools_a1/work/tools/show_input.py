import json,sys,numpy as np
sys.path.insert(0,'tools')
from png import write_png
from shapely.geometry import Polygon
import shapely
d=json.load(open('input.json'))
S=25; W=53; H=27
xs=(np.arange(W*S)+0.5)/S; ys=(H-(np.arange(H*S)+0.5)/S)
X,Y=np.meshgrid(xs,ys)
img=np.full((H*S,W*S,3),255,np.uint8)
def fill(poly,col):
    m=shapely.contains_xy(poly,X,Y); img[m]=col
fill(Polygon(d['outline']),(230,230,200))
cols={'staircase':(200,80,80),'elevator':(80,80,200),'shaft':(60,60,60)}
for c in d['cores']:
    p=c['polygon']; P=Polygon(p['exterior'],p.get('holes',[])) if isinstance(p,dict) else Polygon(p)
    fill(P,cols[c['type']])
for i in range(W+1):
    img[:,min(i*S,W*S-1)]=(150,150,150) if i%5 else (0,0,0)
for j in range(H+1):
    img[min(H*S-1-j*S,H*S-1) if j else H*S-1,:]=(150,150,150) if j%5 else (0,0,0)
write_png('input.png',img)
