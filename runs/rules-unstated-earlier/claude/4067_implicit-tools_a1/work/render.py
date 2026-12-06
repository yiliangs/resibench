import json, zlib, struct, numpy as np, shapely
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
exec(open('check.py').read().split('# door side check')[0].replace("print(","(lambda *a,**k:None)("))
S=25; W_,H_=int(28*S),int(39*S)
xs=(np.arange(W_)+0.5)/S; ys=39-(np.arange(H_)+0.5)/S
XX,YY=np.meshgrid(xs,ys)
img=np.full((H_,W_,3),255,np.uint8)
cols=[(240,180,180),(180,240,180),(180,180,240),(240,240,160),(160,240,240),(240,170,240)]
img[shapely.contains_xy(outl,XX,YY)]=(60,60,60)
for i,p in enumerate(polys):
    lab=None
    for l in L['labels']:
        if p.contains(Point(l['at'])): lab=l
    m=shapely.contains_xy(p,XX,YY)
    if lab is None: c=(255,0,0)
    elif 'unit' not in lab: c=(200,200,200)
    else:
        c=cols[lab['unit']]
        if lab['type']=='balcony': c=(255,255,255)
        if lab['type'] in('bathroom',): c=tuple(int(v*0.8) for v in c)
        if lab['type'] in('corridor',): c=tuple(int(v*0.9) for v in c)
    img[m]=c
for c in d['cores']:
    img[shapely.contains_xy(Polygon(c['polygon']),XX,YY)]=(0,0,0)
for dd in L['doors']:
    m=(XX-dd['at'][0])**2+(YY-dd['at'][1])**2<(dd['width']/2)**2
    img[m&(img.sum(2)<200)]=(255,0,0) if dd['kind']=='room' else (0,0,255)
def png(a,fn):
    h,w,_=a.shape; raw=b''.join(b'\0'+a[i].tobytes() for i in range(h))
    def ch(t,dat): return struct.pack('>I',len(dat))+t+dat+struct.pack('>I',zlib.crc32(t+dat)&0xffffffff)
    open(fn,'wb').write(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+ch(b'IDAT',zlib.compress(raw))+ch(b'IEND',b''))
png(img,'plan.png')
