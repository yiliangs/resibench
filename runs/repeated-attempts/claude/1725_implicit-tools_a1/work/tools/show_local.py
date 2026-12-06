import json,sys,numpy as np
sys.path.insert(0,'tools')
from png import write_png
from frame import *
from shapely.geometry import Polygon
import shapely
d=json.load(open('input.json'))
S=25; U0,V0=-2,3; W=53; H=24
xs=U0+(np.arange(W*S)+0.5)/S; ys=V0+H-(np.arange(H*S)+0.5)/S
X,Y=np.meshgrid(xs,ys)
img=np.full((H*S,W*S,3),255,np.uint8)
def fill(poly,col):
    m=shapely.contains_xy(poly,X,Y); img[m]=col
fill(Polygon([to_local(p) for p in d['outline']]),(230,230,200))
cols={'staircase':(200,80,80),'elevator':(80,80,200),'shaft':(60,60,60)}
for c in d['cores']:
    fill(Polygon([to_local(p) for p in c['polygon']]),cols[c['type']])
for i in range(W+1):
    u=U0+i; img[:,min(i*S,W*S-1)]=(0,0,0) if u%5==0 else (170,170,170)
for j in range(H+1):
    v=V0+j; r=min(H*S-1,H*S-j*S); img[r,:]=(0,0,0) if v%5==0 else (170,170,170)
write_png('local.png',img)
