import json,math,zlib,struct,sys
import numpy as np
from shapely.geometry import Polygon,LineString,Point,MultiPolygon
from shapely.ops import unary_union
import shapely
sys.path.insert(0,'/home/agent/work')
from tf import d,to_local,to_world

LOCAL=True
def tr(pts): return [to_local(p) for p in pts] if LOCAL else pts
def outline(): return Polygon(tr(d['outline']))
def core_polys(world=True):
    out=[]
    for c in d['cores']:
        p=c['polygon']
        if isinstance(p,dict): poly=Polygon(tr(p['exterior']),[tr(h) for h in p.get('holes',[])])
        else: poly=Polygon(tr(p))
        out.append((c['type'],poly))
    return out

def build(lay):
    P=outline()
    f=lay['facade']
    inner=P.buffer(-f,join_style=2)
    ws=[]
    for w in lay['walls']:
        t=w['thickness']
        ls=LineString(w['path'])
        if t>0: ws.append(ls.buffer(t/2,cap_style=2,join_style=2))
        else: ws.append(ls.buffer(0.005,cap_style=2,join_style=2))
    W=unary_union(ws)
    cores=unary_union([p for _,p in core_polys()])
    free=inner.difference(W).difference(cores)
    comps=list(free.geoms) if hasattr(free,'geoms') else [free]
    comps=[c for c in comps if c.area>0.01]
    return P,inner,W,cores,comps

def report(lay,verbose=True):
    P,inner,W,cores,comps=build(lay)
    labs=lay['labels']
    assigned={}
    probs=[]
    for i,l in enumerate(labs):
        pt=Point(l['at'])
        hit=[j for j,c in enumerate(comps) if c.contains(pt)]
        if not hit: probs.append(('label not in space',l)); continue
        j=hit[0]
        if j in assigned: probs.append(('two labels one space',l,labs[assigned[j]]))
        assigned[j]=i
    units={}
    for j,i in assigned.items():
        l=labs[i]; u=l.get('unit','pub')
        units.setdefault(u,[]).append((l['type'],round(comps[j].area,2)))
    unl=[round(c.area,2) for j,c in enumerate(comps) if j not in assigned]
    # check walls overlapping cores
    ov=W.intersection(cores).area
    if verbose:
        for u in sorted(units,key=str):
            tot=sum(a for t,a in units[u] if t!='balcony')
            tgt=d['programme'][u]['net_area'] if u!='pub' else None
            print(u, 'tot',round(tot,1),'tgt',tgt, units[u])
        print('unlabeled',sorted(unl,reverse=True)[:20])
        print('wall-core overlap',round(ov,3))
        for p in probs: print(p)
    return comps,assigned

COL={'living':(240,200,120),'kitchen':(240,140,100),'dining':(230,180,140),'bedroom':(140,190,240),'bathroom':(120,220,220),'corridor':(220,220,160),'storeroom':(180,180,180),'balcony':(200,240,200)}
def png(lay,fn,scale=25):
    P,inner,W,cores,comps=build(lay)
    minx,miny,maxx,maxy=P.bounds
    Wd=int((maxx-minx)*scale)+20; H=int((maxy-miny)*scale)+20
    xs=minx-10/scale+(np.arange(Wd)+0.5)/scale
    ys=maxy+10/scale-(np.arange(H)+0.5)/scale
    X,Y=np.meshgrid(xs,ys)
    img=np.full((H,Wd,3),255,np.uint8)
    img[shapely.contains_xy(P,X,Y)]=(60,60,60)
    labs=lay['labels']
    for j,c in enumerate(comps):
        m=shapely.contains_xy(c,X,Y)
        col=(255,0,255)
        for l in labs:
            if c.contains(Point(l['at'])):
                col=COL.get(l['type'],(0,0,0))
                if 'unit' not in l: col=(255,255,255)
                else:
                    k=l['unit']; col=tuple(min(255,max(0,int(v*0.75+((k*53)%90)))) for v in col)
        img[m]=col
    img[shapely.contains_xy(cores,X,Y)]=(200,0,0)
    for dd in lay['doors']:
        x,y=dd['at']; r=dd['width']/2
        m=(X-x)**2+(Y-y)**2<r*r*0.3
        img[m]=(0,160,0) if dd['kind']=='room' else (0,0,255)
    raw=b''.join(b'\x00'+img[i].tobytes() for i in range(H))
    def chunk(t,data): return struct.pack('>I',len(data))+t+data+struct.pack('>I',zlib.crc32(t+data)&0xffffffff)
    open(fn,'wb').write(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',Wd,H,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b''))
