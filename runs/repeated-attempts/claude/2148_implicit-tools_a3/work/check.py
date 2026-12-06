import json, math, sys, zlib, struct
import numpy as np
import shapely
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, polygonize
import os
d=json.load(open(os.environ.get('INP','input.json')))
def build(L):
    outline=Polygon(d['outline'])
    fac=L['facade']
    inner=outline.buffer(-fac, join_style=2)
    cores=[]
    for k in d['cores']:
        p=k['polygon']
        if isinstance(p,dict): cores.append(Polygon(p['exterior'],p.get('holes',[])))
        else: cores.append(Polygon(p))
    wallgeoms=[]; zero=[]
    for w in L['walls']:
        t=w['thickness']; ls=LineString(w['path'])
        if t==0: zero.append(ls)
        else: wallgeoms.append(ls.buffer(t/2, cap_style=2, join_style=2))
    W=unary_union(wallgeoms) if wallgeoms else Polygon()
    free=inner.difference(W).difference(unary_union(cores))
    pieces=list(polygonize(unary_union([free.boundary]+zero)))
    spaces=[p for p in pieces if free.contains(p.representative_point())]
    return outline,inner,cores,W,spaces,wallgeoms
def run(L, png=None):
    outline,inner,cores,W,spaces,wallgeoms=build(L)
    lab={}
    for i,l in enumerate(L['labels']):
        pt=Point(l['at']); hit=[j for j,s in enumerate(spaces) if s.contains(pt)]
        if not hit: print('LABEL NOT IN SPACE',l); continue
        j=hit[0]
        if j in lab: print('DUP LABEL', l, L['labels'][lab[j]])
        lab[j]=i
    units={}
    for j,s in enumerate(spaces):
        if j not in lab:
            if s.area>0.05: print('unlabeled space %.2f at %s'%(s.area, s.representative_point().coords[0]))
            continue
        l=L['labels'][lab[j]]
        units.setdefault(l.get('unit','pub'),[]).append((l['type'],round(s.area,2)))
    for u in sorted(units, key=str):
        tot=sum(a for t,a in units[u] if t!='balcony')
        print(u, round(tot,2), units[u])
    # core overlap
    for c in cores:
        ov=c.intersection(W).area
        if ov>0.001: print('wall overlaps core',ov)
    # doors
    for dr in L['doors']:
        pt=Point(dr['at'])
        # find wall containing
        best=None
        for w in L['walls']:
            if w['thickness']==0: continue
            ls=LineString(w['path'])
            if ls.distance(pt)<=w['thickness']/2+1e-6: best=w;break
        if best is None:
            # facade?
            print('door not in wall',dr); continue
        ls=LineString(best['path']); s=ls.project(pt); 
        a=ls.interpolate(max(0,s-0.01)); b=ls.interpolate(min(ls.length,s+0.01))
        dx,dy=b.x-a.x,b.y-a.y; n=math.hypot(dx,dy); nx,ny=-dy/n,dx/n
        off=best['thickness']/2+0.08
        sides=[]
        for sg in (1,-1):
            q=Point(pt.x+sg*nx*off, pt.y+sg*ny*off)
            hit=[j for j,sp in enumerate(spaces) if sp.contains(q)]
            if hit and hit[0] in lab:
                l=L['labels'][lab[hit[0]]]; sides.append('%s/%s'%(l['type'],l.get('unit','P')))
            else:
                hc=[k for k,c in enumerate(cores) if c.contains(q)]
                sides.append('core%s'%hc if hc else 'NONE')
        # check door span within wall segment clear of other walls
        print('door',dr['kind'],dr['width'],sides)
    if png: render(L,spaces,lab,cores,W,inner,outline,png)
def render(L,spaces,lab,cores,W,inner,outline,fn,res=30):
    minx,miny,maxx,maxy=outline.bounds
    w=int((maxx-minx)*res)+20; h=int((maxy-miny)*res)+20
    xs=minx-10/res+(np.arange(w)+0.5)/res; ys=maxy+10/res-(np.arange(h)+0.5)/res
    X,Y=np.meshgrid(xs,ys)
    img=np.full((h,w,3),255,np.uint8)
    img[shapely.contains_xy(outline,X,Y)]=(60,60,60)
    pal={0:(255,200,200),1:(200,255,200),2:(200,200,255),3:(255,240,180),'pub':(230,230,230)}
    tcol={'bathroom':-60,'kitchen':-30,'corridor':30,'storeroom':-90,'bedroom':0,'living':15,'dining':15,'balcony':40}
    for j,s in enumerate(spaces):
        m=shapely.contains_xy(s,X,Y)
        if j in lab:
            l=L['labels'][lab[j]]; c=np.array(pal[l.get('unit','pub')])+tcol.get(l['type'],0)
            img[m]=np.clip(c,0,255)
        else: img[m]=(255,0,255)
    for c in cores: img[shapely.contains_xy(c,X,Y)]=(120,120,200)
    for dr in L['doors']:
        x,y=dr['at']; r=dr['width']/2
        m=(X-x)**2+(Y-y)**2<r*r
        img[m & shapely.contains_xy(W,X,Y)]=(255,0,0) if dr['kind']=='entrance' else (0,160,0)
    for l in L['labels']:
        x,y=l['at']; m=(X-x)**2+(Y-y)**2<0.01
        img[m]=(0,0,0)
    raw=b''.join(b'\x00'+img[i].tobytes() for i in range(h))
    def chunk(t,dat): c=struct.pack('>I',len(dat))+t+dat; return c+struct.pack('>I',zlib.crc32(t+dat)&0xffffffff)
    open(fn,'wb').write(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b''))
if __name__=='__main__':
    L=json.load(open(sys.argv[1])); run(L, sys.argv[2] if len(sys.argv)>2 else None)

def deep(L):
    outline,inner,cores,W,spaces,wallgeoms=build(L)
    from shapely.geometry import Point, LineString
    lab={}
    for i,l in enumerate(L['labels']):
        pt=Point(l['at'])
        for j,s in enumerate(spaces):
            if s.contains(pt): lab[j]=i
    def sid(q):
        for j,s in enumerate(spaces):
            if s.contains(q): return j
        return None
    edges=[]
    for dr in L['doors']:
        pt=Point(dr['at']); best=None
        for w in L['walls']:
            if w['thickness']==0: continue
            ls=LineString(w['path'])
            if ls.distance(pt)<=w['thickness']/2+1e-6: best=w;break
        ls=LineString(best['path']); s=ls.project(pt)
        a=ls.interpolate(max(0,s-0.01)); b=ls.interpolate(min(ls.length,s+0.01))
        dx,dy=b.x-a.x,b.y-a.y; n=math.hypot(dx,dy); tx,ty=dx/n,dy/n; nx,ny=-ty,tx
        off=best['thickness']/2+0.05; res=set()
        for sg in (1,-1):
            ids=set()
            for k in (-0.5,0,0.5):
                q=Point(pt.x+k*dr['width']*tx+sg*nx*off, pt.y+k*dr['width']*ty+sg*ny*off)
                ids.add(sid(q))
            if len(ids)!=1 or None in ids: print('BAD DOOR SIDE',dr,ids)
            res|=ids
        ids=[i for i in res if i is not None]
        if len(ids)==2: edges.append(tuple(ids))
    # zero-wall adjacency
    for i in range(len(spaces)):
        for j in range(i+1,len(spaces)):
            g=spaces[i].intersection(spaces[j])
            if g.length>0.5: edges.append((i,j))
    import collections
    adj=collections.defaultdict(set)
    for a,b in edges: adj[a].add(b); adj[b].add(a)
    pub=[j for j in lab if 'unit' not in L['labels'][lab[j]]]
    seen=set(pub); st=list(pub)
    while st:
        x=st.pop()
        for y in adj[x]:
            if y not in seen: seen.add(y); st.append(y)
    for j in lab:
        if j not in seen: print('UNREACHABLE',L['labels'][lab[j]])
    # facade contact
    band=outline.difference(inner)
    for j in lab:
        l=L['labels'][lab[j]]
        if l['type'] in ('living','bedroom','kitchen'):
            c=spaces[j].buffer(0.05).intersection(band).area
            print('facade', l['unit'], l['type'], round(spaces[j].area,1), 'touch' if c>0.05 else 'NO FACADE', 'minw', round(2*max(r for r in [0.1*k for k in range(1,40)] if not spaces[j].buffer(-r/2*0.5*2/2).is_empty)/1,2))
if __name__=='__main__' and len(sys.argv)>3: deep(json.load(open(sys.argv[1])))
