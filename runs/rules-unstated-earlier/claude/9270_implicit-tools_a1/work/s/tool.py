import sys, json, math, zlib, struct
sys.path.insert(0,'s')
from inp import *
import numpy as np
import shapely
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

def back(p): return rot(p, A)

def build(F, walls, labels, doors, out='layout.json', png='plan.png'):
    # walls: (path_local, t); labels: (pt, type, unit); doors: (pt, w, kind)
    W=[{"path":[list(back(p)) for p in path],"thickness":t} for path,t in walls]
    L=[]
    for pt,ty,u in labels:
        d={"at":list(back(pt)),"type":ty}
        if u is not None: d["unit"]=u
        L.append(d)
    Dr=[{"at":list(back(pt)),"width":w,"kind":k} for pt,w,k in doors]
    J={"facade":F,"walls":W,"labels":L,"doors":Dr}
    json.dump(J,open(out,'w'))
    return check(J,png)

def check(J,png):
    F=J['facade']
    P=Polygon(D['outline'])
    band=P.difference(P.buffer(-F,join_style=2))
    cores=[Polygon(c['polygon']) for c in D['cores']]
    wpolys=[]
    for w in J['walls']:
        ls=LineString(w['path'])
        if w['thickness']>0: wpolys.append(ls.buffer(w['thickness']/2,cap_style=2,join_style=2))
        else: wpolys.append(ls.buffer(0.001,cap_style=2,join_style=2))
    WU=unary_union(wpolys)
    free=P.buffer(-F,join_style=2).difference(WU).difference(unary_union(cores))
    # wall-core overlap
    for i,w in enumerate(wpolys):
        for c in cores:
            a=w.intersection(c).area
            if a>0.005: print('wall',i,'overlaps core',round(a,3))
        if not w.difference(P).is_empty and w.difference(P).area>0.005: print('wall',i,'outside outline',round(w.difference(P).area,3))
    spaces=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
    res=[]; units={}
    lab=J['labels']
    for s in spaces:
        ls=[l for l in lab if s.contains(Point(l['at']))]
        if len(ls)!=1:
            if s.area>0.05 or len(ls)>1: print('space area',round(s.area,2),'labels',len(ls), [ (round(x,1),round(y,1)) for x,y in [rot(c) for c in s.representative_point().coords]])
            res.append((s,None)); continue
        l=ls[0]; res.append((s,l))
        u=l.get('unit','pub')
        units.setdefault(u,[]).append((l['type'],round(s.area,2)))
    for l in lab:
        if not any(s.contains(Point(l['at'])) for s in spaces): print('label in wall', l)
    for u in sorted(units,key=str):
        tot=sum(a for t,a in units[u])
        print(u, round(tot,2), units[u])
    render(P,band,cores,wpolys,res,J,png)
    return res

COL={'living':(250,220,120),'kitchen':(250,160,90),'dining':(240,200,150),'bedroom':(140,190,250),'bathroom':(120,230,230),'corridor':(200,200,200),'storeroom':(190,160,220),'balcony':(180,240,160)}
UC=[(255,0,0),(0,160,0),(0,0,255),(200,0,200)]
def render(P,band,cores,wpolys,res,J,png,S=30):
    # local frame rendering
    xs=np.arange(7.5,29.5,1/S); ys=np.arange(-7,11.5,1/S)
    X,Y=np.meshgrid(xs,ys[::-1])
    # local->global
    c,s=math.cos(A),math.sin(A)
    GX=X*c-Y*s; GY=X*s+Y*c
    img=np.full(X.shape+(3,),255,np.uint8)
    def fill(g,col):
        m=shapely.contains_xy(g,GX,GY); img[m]=col; return m
    for sp,l in res:
        if l is None: fill(sp,(255,255,255)); continue
        col=COL[l['type']] if 'unit' in l else (160,160,160)
        m=fill(sp,col)
        if 'unit' in l:
            # unit border tint
            pass
    fill(band,(60,60,60))
    for w in wpolys: fill(w,(30,30,30))
    for cc in cores: fill(cc,(0,0,0))
    for d in J['doors']:
        g=Point(d['at']).buffer(d['width']/2)
        fill(g,(255,0,0) if d['kind']=='entrance' else (255,0,255))
    for l in J['labels']:
        g=Point(l['at']).buffer(0.15)
        fill(g,UC[l['unit']] if 'unit' in l else (0,0,0))
    # grid ticks every 1m
    for i,x in enumerate(xs):
        if abs(x-round(x))<0.5/S: img[:4,i]=(0,0,0); img[-4:,i]=(0,0,0)
    for j,y in enumerate(ys[::-1]):
        if abs(y-round(y))<0.5/S: img[j,:4]=(0,0,0); img[j,-4:]=(0,0,0)
    h,w,_=img.shape
    raw=b''.join(b'\x00'+img[r].tobytes() for r in range(h))
    def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
    open(png,'wb').write(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw))+chunk(b'IEND',b''))
