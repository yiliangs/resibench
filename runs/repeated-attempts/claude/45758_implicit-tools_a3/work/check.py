import json,zlib,struct,sys
import numpy as np
from geo import O,cores
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
import shapely
L=json.load(open('layout.json'))
out=Polygon(O); F=L['facade']
inner=out.buffer(-F,join_style='mitre')
ws=[]
for wl in L['walls']:
    t=max(wl['thickness'],0.002)
    ws.append(LineString(wl['path']).buffer(t/2,cap_style='flat',join_style='mitre'))
cp=[Polygon(c) for c in cores.values()]
wu=unary_union(ws)
for n,c in zip(cores,cp):
    ov=wu.intersection(c).area
    if ov>0.001: print('wall overlaps core',n,round(ov,3))
sp=inner.difference(wu).difference(unary_union(cp))
polys=[g for g in getattr(sp,'geoms',[sp]) if g.area>0.0005]
lab={}
for i,lb in enumerate(L['labels']):
    p=Point(lb['at']); hit=[j for j,g in enumerate(polys) if g.contains(p)]
    if not hit: print('label in no space',lb)
    for j in hit:
        if j in lab: print('two labels in a space',lb,L['labels'][lab[j]])
        lab[j]=i
tot={}
for j,g in enumerate(polys):
    if j in lab:
        lb=L['labels'][lab[j]]; u=lb.get('unit','pub')
        print(u,lb['type'],round(g.area,2))
        if lb['type']!='balcony': tot[u]=tot.get(u,0)+g.area
        else: tot[str(u)+'balc']=tot.get(str(u)+'balc',0)+g.area
    else: print('UNLABELED',round(g.area,3),[round(v,2) for v in g.representative_point().coords[0]])
print({k:round(v,1) for k,v in tot.items()})
# core contacts
for n,c in zip(cores,cp):
    for j,g in enumerate(polys):
        if j in lab and g.distance(c)<0.01:
            lb=L['labels'][lab[j]]; print('touches',n,lb.get('unit','pub'),lb['type'],round(g.intersection(c.buffer(0.01)).length,2))
# doors
for dr in L['doors']:
    p=Point(dr['at']); near=[j for j,g in enumerate(polys) if g.distance(p)<0.2]
    print('door',dr['kind'],[ (L['labels'][lab[j]].get('unit','pub'),L['labels'][lab[j]]['type']) if j in lab else 'unl' for j in near])
# render
S=30; minx,miny,maxx,maxy=out.bounds
Wd=int((maxx-minx)*S)+20; Ht=int((maxy-miny)*S)+20
xs=(np.arange(Wd)-10)/S+minx; ys=maxy-(np.arange(Ht)-10)/S
X,Y=np.meshgrid(xs,ys)
img=np.full((Ht,Wd,3),255,np.uint8)
cols=[(255,200,200),(200,255,200),(200,200,255),(255,255,180)]
tcol={'bathroom':0.6,'kitchen':0.8,'corridor':0.9,'balcony':0.5,'storeroom':0.7}
for j,g in enumerate(polys):
    m=shapely.contains_xy(g,X,Y)
    if j in lab:
        lb=L['labels'][lab[j]]; u=lb.get('unit',3); c=np.array(cols[u])*tcol.get(lb['type'],1.0)
    else: c=(255,0,255)
    img[m]=c
for c in cp: img[shapely.contains_xy(c,X,Y)]=(90,90,90)
for dr in L['doors']:
    m=(X-dr['at'][0])**2+(Y-dr['at'][1])**2<(dr['width']/2)**2
    img[m]=(255,140,0) if dr['kind']=='room' else (255,0,0)
raw=b''.join(b'\x00'+img[r].tobytes() for r in range(Ht))
def ch(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
open('plan.png','wb').write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',Wd,Ht,8,2,0,0,0))+ch(b'IDAT',zlib.compress(raw))+ch(b'IEND',b''))
