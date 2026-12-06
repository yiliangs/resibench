import json, math
from shapely.geometry import Polygon, box, LineString, Point
from shapely.ops import unary_union
from conv import OUT, CORES, to_orig

F=0.38; CW=1.4; DEM=0.20; INT=0.10; COREW=0.20; CORRW=0.10
T4=round(11.74-CW,2); T3=round(11.47-CW,2)
inner=OUT.buffer(-F)
usable=inner.difference(unary_union(CORES))
corrA=box(3.5,T4,20.3,11.74)
corrB=box(20.3,T3,27.43,11.47)
corrMid=box(14.95,11.74,20.3,15.38)
corridor=unary_union([corrA,corrB,corrMid]).intersection(usable)
X13=20.2   # unit1|unit3 boundary
regions={
 4: box(3.5,0,13.39,T4),
 1: box(13.39,0,X13,T4),
 2: unary_union([box(0,11.74,17.2,24),box(0,T4,3.5,11.74)]),
 3: box(X13,0,27.43,T3),
 0: unary_union([box(27.43,0,35,15.2),box(20.3,11.47,29.78,15.2)]),
}
regions={u:r.intersection(usable).difference(corridor) for u,r in regions.items()}
def L(*boxes): return unary_union([box(*b) for b in boxes])
spec=[
 (4,'bedroom',box(3.5,1.2,8.2,5.0)),
 (4,'living',box(3.5,5.0,8.2,T4)),
 (4,'bedroom',box(8.2,1.2,13.39,5.6)),
 (4,'corridor',box(8.2,5.6,11.0,T4)),
 (4,'bathroom',box(11.0,5.6,13.39,7.0)),
 (4,'kitchen',box(11.0,7.0,13.39,T4)),
 (1,'bedroom',box(13.39,1.05,17.2,5.0)),
 (1,'living',box(13.39,5.0,17.2,T4)),
 (1,'storeroom',box(17.2,1.05,X13,3.0)),
 (1,'bathroom',box(17.2,3.0,X13,5.0)),
 (1,'corridor',box(17.2,5.0,X13,7.0)),
 (1,'kitchen',box(17.2,7.0,X13,T4)),
 (2,'corridor',box(3.5,11.74,5.4,15.5)),
 (2,'kitchen',box(5.4,11.74,7.37,15.5)),
 (2,'living',L((3.5,15.5,7.37,24.0),(7.37,20.5,11.5,24.0))),
 (2,'bedroom',box(7.37,18.44,13.39,20.5)),
 (2,'bathroom',box(11.5,20.5,13.39,24.0)),
 (2,'bedroom',box(13.39,18.44,17.2,24.0)),
 (2,'bathroom',box(13.39,13.8,17.2,18.44)),
 (2,'storeroom',box(13.39,11.74,17.2,13.8)),
 (2,'balcony',box(0.0,10.88,3.5,24.0)),
 (3,'bedroom',box(X13,0.1,24.9,3.5)),
 (3,'living',L((X13,3.5,24.9,T3),(24.9,3.5,27.43,5.47))),
 (3,'kitchen',box(24.9,0.1,26.1,3.5)),
 (3,'bathroom',box(26.1,0.1,27.43,3.5)),
 (0,'bedroom',box(27.43,0.1,29.78,5.47)),
 (0,'bedroom',box(29.78,0.1,34.5,3.3)),
 (0,'living',box(29.78,3.3,34.5,11.47)),
 (0,'kitchen',box(29.78,11.47,32.0,14.9)),
 (0,'bathroom',box(32.0,11.47,34.5,14.9)),
 (0,'balcony',box(20.3,11.47,29.78,15.2)),
]
rooms=[]
for u in regions:
    reg=regions[u]
    pieces=[(t,p.intersection(reg)) for uu,t,p in spec if uu==u]
    pieces=[(t,g) for t,g in pieces if g.area>0.05]
    covered=unary_union([g for t,g in pieces])
    leftover=reg.difference(covered)
    ls=[g for g in (leftover.geoms if hasattr(leftover,'geoms') else [leftover]) if g.area>0.05]
    for g in ls:
        rp=g.representative_point();best=None;bd=1e9
        for i,(t,gg) in enumerate(pieces):
            pref=0 if t in ('living','corridor') else 1
            dd=gg.distance(rp)+pref*0.001
            if dd<bd:bd=dd;best=i
        if best is None: pieces.append(('corridor',g))
        else:
            t,gg=pieces[best];pieces[best]=(t,unary_union([gg,g]))
    for t,g in pieces:
        for gg in (g.geoms if hasattr(g,'geoms') else [g]):
            if gg.area>0.05: rooms.append((u,t,gg))
OPEN={(1,'living','kitchen'),(2,'living','kitchen')}
spaces=[(u,t,p) for u,t,p in rooms]+[(-1,'corridor',corridor)]
allsp=spaces+[(-2,'core',c) for c in CORES]
def owner(pt):
    for u,t,p in allsp:
        if p.covers(pt): return (u,t)
    if OUT.covers(pt): return (-3,'facade')
    return (-4,'outside')
edges={}
for u,t,p in allsp:
    for ring in [p.exterior]+list(p.interiors):
        cs=list(ring.coords)
        for i in range(len(cs)-1):
            a,b=cs[i],cs[i+1]
            if math.hypot(a[0]-b[0],a[1]-b[1])<1e-6: continue
            key=tuple(sorted([tuple(round(v,4) for v in a),tuple(round(v,4) for v in b)]))
            mx,my=(a[0]+b[0])/2,(a[1]+b[1])/2
            dx,dy=b[0]-a[0],b[1]-a[1];Ln=math.hypot(dx,dy);nx,ny=-dy/Ln,dx/Ln
            o1=owner(Point(mx+nx*0.02,my+ny*0.02));o2=owner(Point(mx-nx*0.02,my-ny*0.02))
            edges[key]=(a,b,o1,o2)
def thick(o1,o2):
    u1,t1=o1;u2,t2=o2
    if u1 in(-3,-4) or u2 in(-3,-4): return None
    if -2 in(u1,u2): return COREW
    if -1 in (u1,u2):
        return CORRW
    if u1==u2:
        if (u1,t1,t2) in OPEN or (u1,t2,t1) in OPEN: return 0.0
        return INT
    return DEM
walls=[]
for key,(a,b,o1,o2) in edges.items():
    th=thick(o1,o2)
    if th is None: continue
    walls.append({'path':[[round(a[0],3),round(a[1],3)],[round(b[0],3),round(b[1],3)]],'thickness':th})
for c in CORES:
    walls.append({'path':[[round(x,3),round(y,3)] for x,y in c.exterior.coords],'thickness':COREW})
def sel(u,t,cx=None,cy=None):
    cands=[p for uu,tt,p in rooms if uu==u and tt==t]
    if cx is None: return cands[0]
    return min(cands,key=lambda p:(p.representative_point().x-cx)**2+(p.representative_point().y-cy)**2)
def sdoor(pA,pB,width,kind):
    inter=pA.boundary.intersection(pB.boundary)
    segs=[]
    for g in (inter.geoms if hasattr(inter,'geoms') else [inter]):
        if g.geom_type=='LineString' and g.length>0.05: segs.append(g)
        elif g.geom_type=='MultiLineString': segs+=list(g.geoms)
    if not segs:
        # fallback: nearest points
        a=pA.representative_point();b=pB.representative_point()
        pa=pA.boundary.interpolate(pA.boundary.project(b));pb=pB.boundary.interpolate(pB.boundary.project(a))
        mx,my=(pa.x+pb.x)/2,(pa.y+pb.y)/2
    else:
        s=max(segs,key=lambda g:g.length);m=s.interpolate(0.5,normalized=True);mx,my=m.x,m.y
    return {'at':[round(mx,3),round(my,3)],'width':width,'kind':kind}
stairs=[c for c in CORES]  # core0 stairA, core1 stairB
stairA=CORES[0];stairB=CORES[1]
doors=[]
# unit4
h4=sel(4,'corridor');l4=sel(4,'living');k4=sel(4,'kitchen');b4=sel(4,'bathroom')
bd4a=sel(4,'bedroom',5.8,3);bd4b=sel(4,'bedroom',10.8,3)
doors+=[sdoor(h4,corridor,1.0,'entrance'),sdoor(h4,l4,0.8,'room'),sdoor(h4,k4,0.8,'room'),
        sdoor(h4,b4,0.8,'room'),sdoor(h4,bd4b,0.8,'room'),sdoor(l4,bd4a,0.8,'room')]
# unit1
l1=sel(1,'living');bd1=sel(1,'bedroom');h1=sel(1,'corridor');ba1=sel(1,'bathroom');st1=sel(1,'storeroom');k1=sel(1,'kitchen')
doors+=[sdoor(l1,corridor,1.0,'entrance'),sdoor(l1,bd1,0.8,'room'),sdoor(l1,h1,0.8,'room'),
        sdoor(h1,ba1,0.8,'room'),sdoor(ba1,st1,0.8,'room'),sdoor(l1,k1,0.8,'room')]
# unit2
h2=sel(2,'corridor',4.4,13);l2=sel(2,'living');k2=sel(2,'kitchen')
bd2a=sel(2,'bedroom',10,19.5);bd2b=sel(2,'bedroom',15,21)
ba2pub=sel(2,'bathroom',12.4,22);ba2priv=sel(2,'bathroom',15,16);st2=sel(2,'storeroom');bal2=sel(2,'balcony')
doors+=[sdoor(h2,corridor,1.0,'entrance'),sdoor(h2,l2,0.8,'room'),sdoor(l2,bd2a,0.8,'room'),
        sdoor(l2,bd2b,0.8,'room'),sdoor(l2,ba2pub,0.8,'room'),sdoor(bd2b,ba2priv,0.8,'room'),
        sdoor(ba2priv,st2,0.8,'room'),sdoor(bal2,l2,0.8,'room'),sdoor(l2,k2,0.8,'room')]
# unit3
l3=sel(3,'living');bd3=sel(3,'bedroom');ba3=sel(3,'bathroom');k3=sel(3,'kitchen')
doors+=[sdoor(l3,corridor,1.0,'entrance'),sdoor(l3,bd3,0.8,'room'),sdoor(l3,ba3,0.8,'room'),sdoor(l3,k3,0.8,'room')]
# unit0
l0=sel(0,'living');bd0a=sel(0,'bedroom',28.6,3);bd0b=sel(0,'bedroom',32,1.5);k0=sel(0,'kitchen');ba0=sel(0,'bathroom')
bal0=sel(0,'balcony')
doors+=[sdoor(l0,stairB,1.0,'entrance'),sdoor(l0,bd0a,0.8,'room'),sdoor(l0,bd0b,0.8,'room'),
        sdoor(l0,k0,0.8,'room'),sdoor(l0,ba0,0.8,'room'),sdoor(bal0,k0,0.8,'room')]
# corridor to stairs
doors+=[sdoor(corridor,stairA,1.0,'room'),sdoor(corridor,stairB,1.0,'room')]
labels=[]
for u,t,p in rooms:
    labels.append({'at':list(p.representative_point().coords[0]),'type':t,'unit':u})
labels.append({'at':[11.9,11.1],'type':'corridor'})
def wr(w):
    if w['thickness']<=0: return None
    return LineString(w['path']).buffer(w['thickness']/2.0,cap_style=2,join_style=2)
wu=unary_union([r for r in (wr(w) for w in walls) if r])
free=inner.difference(unary_union(CORES)).difference(wu)
regs=[g for g in (free.geoms if hasattr(free,'geoms') else [free]) if g.area>0.05]
net={};unassigned=0
for g in regs:
    rp=g.representative_point();best=None
    for u,t,p in rooms:
        if p.covers(rp):best=(u,t);break
    if best is None and corridor.covers(rp):best=(-1,'corridor')
    if best is None: unassigned+=g.area;continue
    u,t=best
    if u>=0 and t!='balcony': net[u]=net.get(u,0)+g.area
targets={0:72,1:61,2:91,3:63,4:72}
print('NET:',{k:round(v,1) for k,v in sorted(net.items())})
for u in range(5):
    n=net.get(u,0);print('unit',u,'%.1f'%n,'dev %+.1f%%'%(100*(n-targets[u])/targets[u]))
band=OUT.difference(inner)
covered=unary_union([free,wu,unary_union(CORES),band])
print('tiling %.3f unused %.1f unassigned %.1f nregs %d corr %.1f'%(covered.area/OUT.area,OUT.area-covered.area,unassigned,len(regs),corridor.area))
def clean(path):
    pts=to_orig(path);closed=len(pts)>2 and pts[0]==pts[-1];out=[]
    for p in pts:
        if not out or out[-1]!=p: out.append(p)
    if closed and out[0]!=out[-1]: out.append(out[0])
    return out
walls=[w for w in walls if len(set(map(tuple,clean(w['path']))))>=2]
out={'facade':F,
 'walls':[{'path':clean(w['path']),'thickness':w['thickness']} for w in walls],
 'labels':[{'at':to_orig([l['at']])[0],'type':l['type'],**({'unit':l['unit']} if 'unit' in l else {})} for l in labels],
 'doors':[{'at':to_orig([d['at']])[0],'width':d['width'],'kind':d['kind']} for d in doors]}
json.dump(out,open('layout.json','w'))
print('wrote',len(walls),'walls',len(labels),'labels',len(doors),'doors')
