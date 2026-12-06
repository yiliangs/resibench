import sys, json, zlib, struct
sys.path.insert(0,'/home/agent/work/tools')
from common import *
import numpy as np, shapely
from shapely.geometry import MultiPolygon

def build(spec):
    F=spec['facade']
    inner=OUT.buffer(-F,join_style=2)
    wpolys=[]
    for w in spec['walls']:
        t=w['t']; ls=LineString(w['p'])
        wpolys.append(ls.buffer(max(t/2,0.002),cap_style=2,join_style=2))
    W=unary_union(wpolys)
    core=unary_union([p for t,p in CORES])
    free=inner.difference(W).difference(core)
    geoms=list(free.geoms) if hasattr(free,'geoms') else [free]
    return inner,W,core,geoms,wpolys

def report(spec, verbose=True):
    inner,W,core,geoms,wpolys=build(spec)
    lab=spec['labels']
    assign={}
    units={}
    probs=[]
    for i,l in enumerate(lab):
        pt=Point(l['at'])
        hit=[j for j,g in enumerate(geoms) if g.contains(pt)]
        if not hit: probs.append(('label not in space',l)); continue
        j=hit[0]
        if j in assign: probs.append(('two labels same space',l,lab[assign[j]]))
        assign[j]=i
        a=geoms[j].area
        u=l.get('unit')
        units.setdefault(u,0); units[u]+=a
        if verbose: print(f"{str(u):4} {l['type']:10} {a:6.2f}  {l['at']}")
    for j,g in enumerate(geoms):
        if j not in assign and g.area>0.05: probs.append(('unlabelled',round(g.area,2),[round(v,2) for v in g.representative_point().coords[0]]))
    print('UNITS',{k:round(v,1) for k,v in units.items()})
    # adjacency: units touching cores
    for j,i in assign.items():
        l=lab[i]
        if l.get('unit') is not None:
            if geoms[j].buffer(0.02).intersects(core): probs.append(('touches core',l))
    # doors
    for d in spec['doors']:
        p=Point(d['at'])
        # find wall containing
        ws=[k for k,wp in enumerate(wpolys) if wp.buffer(0.01).contains(p)]
        if not ws: probs.append(('door not in wall',d)); continue
        w=spec['walls'][ws[0]]; pts=w['p']
        # find segment
        best=None
        for a,b in zip(pts[:-1],pts[1:]):
            s=LineString([a,b]); dd=s.distance(p)
            if best is None or dd<best[0]: best=(dd,a,b)
        _,a,b=best
        dx,dy=b[0]-a[0],b[1]-a[1]; Ln=math.hypot(dx,dy); dx/=Ln; dy/=Ln
        nx,ny=-dy,dx; off=w['t']/2+0.06
        sides=[]
        for sgn in (1,-1):
            got=None
            for k in (-1,0,1):
                q=Point(p.x+sgn*nx*off+k*dx*d['w']/2*0.95, p.y+sgn*ny*off+k*dy*d['w']/2*0.95)
                h=[j for j,g in enumerate(geoms) if g.contains(q)]
                hh=h[0] if h else None
                if k==-1: got=hh
                elif hh!=got: got='X'
            sides.append(got)
        names=[]
        for sd in sides:
            if sd is None or sd=='X' or sd not in assign: names.append(str(sd))
            else:
                l=lab[assign[sd]]; names.append(f"{l['type']}/{l.get('unit')}")
        if verbose: print('door',d['at'],d['kind'],names)
        if any(n in ('None','X') or n.isdigit() for n in names): probs.append(('door bad',d,names))
    for pr in probs: print('PROB',pr)
    return geoms,assign

def toglobal(spec):
    out={"facade":spec['facade'],"walls":[],"labels":[],"doors":[]}
    for w in spec['walls']:
        out['walls'].append({"path":[list(G(p)) for p in w['p']],"thickness":w['t']})
    for l in spec['labels']:
        d={"at":list(G(l['at'])),"type":l['type']}
        if l.get('unit') is not None: d['unit']=l['unit']
        out['labels'].append(d)
    for d in spec['doors']:
        out['doors'].append({"at":list(G(d['at'])),"width":d['w'],"kind":d['kind']})
    return out

def png(spec, fn, res=0.05):
    inner,W,core,geoms,wp=build(spec)
    minx,miny,maxx,maxy=OUT.bounds
    nx=int((maxx-minx)/res)+1; ny=int((maxy-miny)/res)+1
    xs=minx+np.arange(nx)*res; ys=maxy-np.arange(ny)*res
    X,Y=np.meshgrid(xs,ys)
    img=np.full((ny,nx,3),255,np.uint8)
    img[shapely.contains_xy(OUT,X,Y)]=(60,60,60)
    cols=[(250,200,200),(200,250,200),(200,200,250),(250,250,180),(230,230,230)]
    lab=spec['labels']
    for j,g in enumerate(geoms):
        u=None
        for l in lab:
            if g.contains(Point(l['at'])): u=l.get('unit'); t=l['type']; break
        else:
            img[shapely.contains_xy(g,X,Y)]=(255,0,255); continue
        c=cols[u] if u is not None else cols[4]
        if t in('bathroom','storeroom'): c=tuple(int(v*0.8) for v in c)
        if t=='corridor' and u is not None: c=tuple(int(v*0.9) for v in c)
        img[shapely.contains_xy(g,X,Y)]=c
    img[shapely.contains_xy(core,X,Y)]=(0,0,0)
    for d in spec['doors']:
        m=(X-d['at'][0])**2+(Y-d['at'][1])**2<(d['w']/2)**2
        img[m & shapely.contains_xy(W.buffer(0.01),X,Y)]=(255,140,0)
    raw=b''.join(b'\x00'+img[r].tobytes() for r in range(ny))
    def chunk(t,d): return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
    open(fn,'wb').write(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',nx,ny,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b''))

def fromglobal(out):
    sp={'facade':out['facade'],'walls':[],'labels':[],'doors':[]}
    for w in out['walls']: sp['walls'].append({'t':w['thickness'],'p':[list(L(p)) for p in w['path']]})
    for l in out['labels']:
        d={'at':list(L(l['at'])),'type':l['type']}
        if 'unit' in l: d['unit']=l['unit']
        sp['labels'].append(d)
    for d in out['doors']: sp['doors'].append({'at':list(L(d['at'])),'w':d['width'],'kind':d['kind']})
    return sp

def facade_check(spec):
    inner,Wl,core,geoms,wp=build(spec)
    band=OUT.difference(inner)
    for l in spec['labels']:
        if l['type'] in ('living','bedroom','kitchen'):
            for g in geoms:
                if g.contains(Point(l['at'])):
                    ln=g.buffer(0.02).intersection(band.buffer(0.01)).area/0.03
                    if ln<1.5: print('NO/LOW FACADE',l, round(ln,2))
