import json,sys
import numpy as np, shapely
from shapely.geometry import Point,LineString
from sim import simulate,report
from geo import toL,toW
from png import write_png
L=json.load(open(sys.argv[1]))
parts,wb,cores,inner=simulate(L)
res,probs=report(L,parts)
tot={}
for lb,p in res:
    u=lb.get('unit','PUB'); 
    print(u,lb['type'],round(p.area,2), 'L-at',[round(a,2) for a in toL(lb['at'])])
    if lb['type']!='balcony': tot[u]=tot.get(u,0)+p.area
print({k:round(v,1) for k,v in tot.items()})
for pr in probs: print('PROB',pr)
# doors: check spaces on either side
from shapely.ops import unary_union
for d in L['doors']:
    pt=Point(d['at'])
    near=[(lb['type'],lb.get('unit')) for lb,p in res if p.distance(pt)<0.2]
    print('door',d['kind'],[round(a,2) for a in toL(d['at'])],near)
# render local frame
res_m=0.04
us=np.arange(4.0,28.5,res_m); vs=np.arange(10.0,-13.6,-res_m)
UU,VV=np.meshgrid(us,vs)
import math
th=math.radians(58.9); c,s=math.cos(th),math.sin(th)
X=UU*c-VV*s; Y=UU*s+VV*c
img=np.full(UU.shape+(3,),255,np.uint8)
from geo import O
img[shapely.contains_xy(O,X,Y)]=(60,60,60)
pal={0:(120,170,255),1:(130,220,130),2:(255,190,120),3:(230,140,200),'PUB':(250,250,120)}
shade={'living':1.0,'kitchen':0.85,'bedroom':0.7,'bathroom':0.55,'corridor':0.92,'storeroom':0.5,'balcony':0.4}
for lb,p in res:
    col=np.array(pal[lb.get('unit','PUB')])*shade[lb['type']]
    img[shapely.contains_xy(p,X,Y)]=col.astype(np.uint8)
for i,p in enumerate(parts):
    if not any(p is q for _,q in res): img[shapely.contains_xy(p,X,Y)]=(255,0,0)
for cpoly in cores: img[shapely.contains_xy(cpoly,X,Y)]=(150,150,150)
# grid lines each 1m
for u in range(5,29):
    j=int((u-4.0)/res_m); img[::4,j]=(0,0,0)
for v in range(-13,10):
    i=int((10.0-v)/res_m); img[i,::4]=(0,0,0)
for d in L['doors']:
    u,v=toL(d['at']); i=int((10.0-v)/res_m); j=int((u-4.0)/res_m)
    img[i-3:i+4,j-3:j+4]=(255,0,0)
for lb in L['labels']:
    u,v=toL(lb['at']); i=int((10.0-v)/res_m); j=int((u-4.0)/res_m)
    img[i-2:i+3,j-2:j+3]=(0,0,0)
write_png('/home/agent/work/s/plan.png',img)
