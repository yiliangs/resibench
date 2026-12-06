import json, sys, zlib, struct
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize
import shapely
from base import O, P
CORES=[Polygon([[32.5, 8.45], [30.94, 8.44], [30.92, 12.52], [33.49, 12.53], [33.51, 8.44], [32.5, 8.44]]),
       Polygon([[12.56, 17.45], [10.99, 17.44], [10.97, 21.52], [13.51, 21.53], [13.53, 17.43], [12.56, 17.43]])]
PROG={0:(2.5,62),1:(2.5,61),2:(3.5,76),3:(4.5,98),4:(3.5,76)}
def wallgeom(w):
    t=w['thickness']; ls=LineString(w['path'])
    return ls.buffer(max(t,0.004)/2, cap_style=2, join_style=2)
def evaluate(L, png=None, verbose=True):
    f=L['facade']
    inner=P.buffer(-f, join_style=2)
    W=unary_union([wallgeom(w) for w in L['walls']])
    free=inner.difference(W).difference(unary_union(CORES))
    polys=[g for g in getattr(free,'geoms',[free]) if g.area>0.01]
    spaces=[]
    for g in polys:
        labs=[l for l in L['labels'] if g.contains(Point(l['at']))]
        spaces.append((g,labs))
    units={}
    probs=[]
    for g,labs in spaces:
        if len(labs)==0: probs.append(f"UNLABELED area {g.area:.2f} at {g.representative_point().coords[0]}")
        if len(labs)>1: probs.append(f"MULTI labels {[(l['type'],l.get('unit')) for l in labs]} area {g.area:.2f}")
        if labs:
            l=labs[0]; u=l.get('unit','pub')
            units.setdefault(u,[]).append((l['type'],round(g.area,2)))
    for l in L['labels']:
        if not any(g.contains(Point(l['at'])) for g,_ in spaces): probs.append(f"label in no space {l}")
    if verbose:
        for u in sorted(units,key=str):
            tot=sum(a for t,a in units[u] if t!='balcony')
            tgt=PROG.get(u,(0,0))[1]
            print(u, PROG.get(u), 'net=%.1f'%tot, 'dev=%.1f%%'%((tot-tgt)/tgt*100 if tgt else 0), units[u])
        for p in probs: print(p)
    # doors
    lab_of=[]
    def space_at(pt):
        for i,(g,labs) in enumerate(spaces):
            if g.contains(Point(pt)): return i
        return None
    adj=[]
    for d in L['doors']:
        p=Point(d['at'])
        best=None
        for w in L['walls']:
            ls=LineString(w['path'])
            dd=ls.distance(p)
            if dd<0.02 and (best is None or dd<best[0]): best=(dd,w,ls)
        if best is None:
            # facade?
            print("DOOR not on wall", d); continue
        _,w,ls=best
        s=ls.project(p); a=ls.interpolate(max(s-0.01,0)); b=ls.interpolate(min(s+0.01,ls.length))
        dx,dy=b.x-a.x,b.y-a.y; n=(dx*dx+dy*dy)**.5; nx,ny=-dy/n,dx/n
        off=w['thickness']/2+0.08
        s1=space_at((p.x+nx*off,p.y+ny*off)); s2=space_at((p.x-nx*off,p.y-ny*off))
        def nm(i):
            if i is None: return None
            labs=spaces[i][1]
            return (labs[0]['type'],labs[0].get('unit','pub')) if labs else ('?',)
        # check opening width fits along wall within the space
        okw=True
        for sg in (-1,1):
            q=ls.interpolate(min(max(s+sg*d['width']/2,0),ls.length))
            for side in (1,-1):
                qq=(q.x+side*nx*off,q.y+side*ny*off)
                if space_at(qq) not in (s1,s2): okw=False
        if s1 is None or s2 is None or not okw:
            print("DOOR problem", d, nm(s1), nm(s2), 'widthok' if okw else 'WIDTH-BAD')
        adj.append((s1,s2,d))
        if verbose>1: print('door',d['at'],nm(s1),nm(s2))
    # zero walls connect
    for w0 in L['walls']:
        if w0['thickness']==0:
            ls=LineString(w0['path'])
            for k in range(len(w0['path'])-1):
                (x1,y1),(x2,y2)=w0['path'][k],w0['path'][k+1]
                mx,my=(x1+x2)/2,(y1+y2)/2; n=((x2-x1)**2+(y2-y1)**2)**.5; nx,ny=-(y2-y1)/n,(x2-x1)/n
                a=space_at((mx+nx*0.1,my+ny*0.1)); b=space_at((mx-nx*0.1,my-ny*0.1))
                adj.append((a,b,None))
    # windows
    band=P.difference(inner)
    for g,labs in spaces:
        if labs and labs[0]['type'] in ('living','bedroom','kitchen','balcony'):
            ln=g.boundary.intersection(band.buffer(0.01)).length
            if ln<1.0: print('NO WINDOW?',labs[0]['type'],labs[0].get('unit'),round(ln,2))
    # reachability per unit
    import collections
    G=collections.defaultdict(set)
    for a,b,d in adj:
        if a is not None and b is not None: G[a].add(b); G[b].add(a)
    pub=[i for i,(g,labs) in enumerate(spaces) if labs and 'unit' not in labs[0]]
    seen=set(pub); st=list(pub)
    while st:
        x=st.pop()
        for y in G[x]:
            if y not in seen: seen.add(y); st.append(y)
    for i,(g,labs) in enumerate(spaces):
        if labs and i not in seen: print("UNREACHABLE", labs[0]['type'], labs[0].get('unit'), round(g.area,1))
    if png: render(L, spaces, W, inner, png)
    return spaces
COL={0:(230,120,120),1:(120,200,120),2:(120,140,230),3:(230,200,90),4:(200,120,220),'pub':(200,200,200)}
def render(L,spaces,W,inner,fn,scale=30):
    minx,miny,maxx,maxy=-0.5,-0.5,41.5,28
    w=int((maxx-minx)*scale); h=int((maxy-miny)*scale)
    xs=minx+(np.arange(w)+.5)/scale; ys=maxy-(np.arange(h)+.5)/scale
    X,Y=np.meshgrid(xs,ys)
    img=np.full((h,w,3),255,np.uint8)
    img[shapely.contains_xy(P,X,Y)]=(60,60,60)
    for g,labs in spaces:
        m=shapely.contains_xy(g,X,Y)
        if labs:
            c=np.array(COL[labs[0].get('unit','pub')])
            t=labs[0]['type']
            if t=='balcony': c=(c*0.5+127).astype(int)
            if t in('corridor',): c=(c*0.8).astype(int)
            if t in('bathroom','storeroom'): c=(c*0.65).astype(int)
            img[m]=c
        else: img[m]=(255,0,0)
    for c in CORES: img[shapely.contains_xy(c,X,Y)]=(0,0,0)
    for d in L['doors']:
        x,y=d['at']; r=d['width']/2
        m=(abs(X-x)<0.12)&(abs(Y-y)<0.12)
        img[m]=(255,255,255) if d['kind']=='room' else (255,0,255)
    for l in L['labels']:
        x,y=l['at']; m=(abs(X-x)<0.08)&(abs(Y-y)<0.08); img[m]=(0,0,0)
    # grid every 1m ticks
    for gx in range(0,42):
        i=int((gx-minx)*scale)
        if 0<=i<w: img[h-8:h,i]=(0,0,0)
    for gy in range(0,28):
        j=int((maxy-gy)*scale)
        if 0<=j<h: img[j,0:8]=(0,0,0)
    raw=b''.join(b'\x00'+img[r].tobytes() for r in range(h))
    def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
    png=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw,6))+chunk(b'IEND',b'')
    open(fn,'wb').write(png)
if __name__=='__main__':
    L=json.load(open(sys.argv[1])); evaluate(L, png=sys.argv[2] if len(sys.argv)>2 else None, verbose=2 if '-v' in sys.argv else 1)
