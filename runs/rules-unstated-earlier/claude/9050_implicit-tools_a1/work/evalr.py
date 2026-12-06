import json, math, sys, zlib, struct
import numpy as np
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
import shapely
import os
inp=json.load(open(os.environ.get('INP','input.json')))
def poly_of(pg):
    if isinstance(pg,dict): return Polygon(pg['exterior'],pg.get('holes',[]))
    return Polygon(pg)
def evaluate(lay, png=None, verbose=True):
    outline=Polygon(inp['outline'])
    f=lay['facade']
    inner=outline.buffer(-f, join_style=2)
    cores=[poly_of(c['polygon']) for c in inp['cores']]
    coreU=unary_union([Polygon(p.exterior) for p in cores])
    wpolys=[]; zl=[]
    for w in lay['walls']:
        ls=LineString(w['path'])
        if w['thickness']>0: wpolys.append(ls.buffer(w['thickness']/2, cap_style=2, join_style=2))
        else: zl.append(ls)
    W=unary_union(wpolys)
    free=inner.difference(W).difference(coreU)
    if zl: free=free.difference(unary_union(zl).buffer(0.002))
    faces=list(free.geoms) if hasattr(free,'geoms') else [free]
    faces=[p for p in faces if p.area>0.01]
    labs={}
    rooms=[]
    for i,lb in enumerate(lay['labels']):
        pt=Point(lb['at'])
        hit=[j for j,p in enumerate(faces) if p.contains(pt)]
        if not hit: print('LABEL MISS',lb); continue
        j=hit[0]
        if j in labs: print('DUP LABEL',lb,lay['labels'][labs[j]])
        labs[j]=i
    unit_area={}
    for j,p in enumerate(faces):
        if j not in labs:
            if verbose and p.area>0.0: print('unlabelled face area %.2f at %s'%(p.area, p.representative_point().coords[0]))
            continue
        lb=lay['labels'][labs[j]]
        u=lb.get('unit')
        rooms.append((u,lb['type'],p))
        if lb['type']!='balcony' and u is not None:
            unit_area[u]=unit_area.get(u,0)+p.area
    prog={p['unit_index']:p for p in inp['programme']}
    tot=0
    for u in sorted(unit_area):
        tot+=unit_area[u]
        print('unit',u,'area %.1f target %d  (%+.1f%%)'%(unit_area[u],prog[u]['net_area'],100*(unit_area[u]/prog[u]['net_area']-1)))
        for (uu,t,p) in rooms:
            if uu==u:
                b=p.minimum_rotated_rectangle
                print('   %-9s %.1f'%(t,p.area))
    for (uu,t,p) in rooms:
        if uu is None: print('public',t,'%.1f'%p.area)
    print('total units %.1f'%tot)
    # doors
    def face_at(pt):
        for k,(u,t,p) in enumerate(rooms):
            if p.contains(Point(pt)): return k
        return None
    for d in lay['doors']:
        # find wall containing
        best=None
        for w in lay['walls']:
            ls=LineString(w['path'])
            dd=ls.distance(Point(d['at']))
            if best is None or dd<best[0]: best=(dd,w,ls)
        dd,w,ls=best
        if dd>0.02: print('DOOR off wall',d,dd)
        # direction of segment
        pr=ls.project(Point(d['at']))
        a=ls.interpolate(max(pr-0.01,0)); b=ls.interpolate(min(pr+0.01,ls.length))
        dx,dy=b.x-a.x,b.y-a.y; L=math.hypot(dx,dy); dx/=L; dy/=L
        nx,ny=-dy,dx
        off=w['thickness']/2+0.08
        sides=[]
        for sgn in (1,-1):
            for along in (-d['width']/2+0.05,0,d['width']/2-0.05):
                pt=(d['at'][0]+sgn*nx*off+dx*along, d['at'][1]+sgn*ny*off+dy*along)
                sides.append(face_at(pt))
        A=set(sides[:3]); B=set(sides[3:])
        def nm(k): return None if k is None else (rooms[k][0],rooms[k][1])
        if len(A)!=1 or len(B)!=1 or None in A or None in B:
            print('DOOR BAD',d,[nm(k) for k in sides])
        else:
            if verbose: print('door',d['kind'],nm(A.pop()),'<->',nm(B.pop()))
    if png: render(outline,inner,W,coreU,rooms,lay,png)
    return rooms,unit_area
COL={'living':(250,220,150),'kitchen':(250,170,120),'dining':(240,200,120),'bedroom':(160,200,250),'bathroom':(150,230,230),'corridor':(230,230,230),'storeroom':(200,180,220),'balcony':(200,240,180)}
def render(outline,inner,W,coreU,rooms,lay,fn,scale=30):
    minx,miny,maxx,maxy=outline.bounds
    Wd=int((maxx-minx)*scale)+20; Ht=int((maxy-miny)*scale)+20
    xs=minx+(np.arange(Wd)-10+0.5)/scale; ys=maxy-(np.arange(Ht)-10+0.5)/scale
    X,Y=np.meshgrid(xs,ys)
    img=np.full((Ht,Wd,3),255,np.uint8)
    def fill(g,col):
        m=shapely.contains_xy(g,X,Y); img[m]=col
    fill(outline,(60,60,60))
    fill(inner,(255,255,255))
    for (u,t,p) in rooms:
        c=COL.get(t,(255,0,255))
        if u is None: c=(255,255,140)
        else: c=tuple(int(v*(0.75+0.05*(u%6))) for v in c)
        fill(p,c)
    if not W.is_empty: fill(W,(40,40,40))
    fill(coreU,(255,80,80))
    for d in lay['doors']:
        fill(Point(d['at']).buffer(d['width']/2),(0,160,0) if d['kind']=='room' else (0,0,255))
    for lb in lay['labels']:
        fill(Point(lb['at']).buffer(0.15),(0,0,0))
    raw=b''.join(b'\x00'+img[r].tobytes() for r in range(Ht))
    def chunk(t,data): return struct.pack('>I',len(data))+t+data+struct.pack('>I',zlib.crc32(t+data)&0xffffffff)
    png=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',Wd,Ht,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw,6))+chunk(b'IEND',b'')
    open(fn,'wb').write(png)
if __name__=='__main__':
    lay=json.load(open(sys.argv[1]))
    evaluate(lay, png=sys.argv[2] if len(sys.argv)>2 else None)
