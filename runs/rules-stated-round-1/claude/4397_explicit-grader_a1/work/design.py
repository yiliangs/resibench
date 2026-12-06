import json, math, sys
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
P=json.load(open('in.json'))
F=0.35
# rotation
o=P['outline']; n=len(o); s=0; w=0
for i in range(n):
    a=o[i]; b=o[(i+1)%n]
    L=math.hypot(b[0]-a[0],b[1]-a[1]); ang=math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))%90
    if abs(ang-81)<2: s+=ang*L; w+=L
A=s/w; t=math.radians(90-A); C,S=math.cos(t),math.sin(t)
def toL(p): return (C*p[0]-S*p[1], S*p[0]+C*p[1])
def toG(p): return (round(C*p[0]+S*p[1],2), round(-S*p[0]+C*p[1],2))
outL=Polygon([toL(p) for p in o])
cores=[]
for k in P['cores']:
    pg=k['polygon']
    if isinstance(pg,dict): cores.append(Polygon([toL(p) for p in pg['exterior']],[[toL(p) for p in h] for h in pg['holes']]))
    else: cores.append(Polygon([toL(p) for p in pg]))
coresolid=[Polygon(c.exterior) for c in cores]

R={}  # id -> dict
def room(rid,unit,typ,*rects,lab=None):
    R[rid]=dict(unit=unit,type=typ,rects=list(rects),lab=lab)
OPEN=set(); OVR=[]; DOORS=[]
def op(a,b): OPEN.add(frozenset((a,b)))
def ovr(axis,c,lo,hi,th): OVR.append((axis,c,lo,hi,th))
def door(a,b,pos,width=0.8,kind='room'): DOORS.append((a,b,pos,width,kind))
exec(open(sys.argv[1]).read())

def thick(a,b):
    ra,rb=R[a],R[b]
    if ra['type']=='core' or rb['type']=='core': return 0.25
    if ra['unit']!=rb['unit']: return 0.25
    if frozenset((a,b)) in OPEN: return 0.0
    return 0.1
E=1e-6
segs=[]  # (axis,c,lo,hi,t,a,b)
ids=list(R)
for i in range(len(ids)):
    for j in range(i+1,len(ids)):
        a,b=ids[i],ids[j]
        for ra in R[a]['rects']:
            for rb in R[b]['rects']:
                for (x1,x2) in ((ra[2],rb[0]),(ra[0],rb[2])):
                    if abs(x1-x2)<E:
                        lo=max(ra[1],rb[1]); hi=min(ra[3],rb[3])
                        if hi-lo>E: segs.append(['u',x1,lo,hi,thick(a,b),a,b])
                for (y1,y2) in ((ra[3],rb[1]),(ra[1],rb[3])):
                    if abs(y1-y2)<E:
                        lo=max(ra[0],rb[0]); hi=min(ra[2],rb[2])
                        if hi-lo>E: segs.append(['v',y1,lo,hi,thick(a,b),a,b])
for sg in segs:
    for (ax,c,lo,hi,th) in OVR:
        if sg[0]==ax and abs(sg[1]-c)<E and sg[2]>=lo-E and sg[3]<=hi+E: sg[4]=th
half=outL.buffer(-F/2,join_style=2)
def pts(sg):
    ax,c,lo,hi=sg[:4]
    return ((c,lo),(c,hi)) if ax=='u' else ((lo,c),(hi,c))
# clip
walls=[]
for sg in segs:
    p0,p1=pts(sg)
    g=LineString([p0,p1]).intersection(half)
    if g.is_empty: continue
    geoms=[g] if g.geom_type=='LineString' else [x for x in getattr(g,'geoms',[]) if x.geom_type=='LineString']
    for gg in geoms:
        cs=list(gg.coords)
        if len(cs)<2 or gg.length<1e-3: continue
        walls.append(dict(p=[list(cs[0]),list(cs[-1])],t=sg[4],ax=sg[0],a=sg[5],b=sg[6]))
# extend at L corners
def key(p): return (round(p[0],4),round(p[1],4))
from collections import defaultdict
ends=defaultdict(list)
for wi,wl in enumerate(walls):
    for k in (0,1): ends[key(wl['p'][k])].append((wi,k))
for pt,lst in ends.items():
    for (wi,k) in lst:
        wl=walls[wi]
        others=[(wj,kk) for (wj,kk) in lst if wj!=wi]
        if not others: continue
        if any(walls[wj]['ax']==wl['ax'] for wj,_ in others): continue
        perp=[wj for wj,_ in others]
        # T with split crossbar: perpendicular walls collinear with each other -> two of them
        if len(perp)>=2: continue
        ext=walls[perp[0]]['t']/2
        if ext<=0: continue
        p=wl['p']; q=p[1-k]; e=p[k]
        dx=e[0]-q[0]; dy=e[1]-q[1]; L=math.hypot(dx,dy)
        wl.setdefault('ext',[0,0])[k]=ext
for wl in walls:
    ex=wl.get('ext',[0,0]); p=wl['p']
    dx=p[1][0]-p[0][0]; dy=p[1][1]-p[0][1]; L=math.hypot(dx,dy); ux,uy=dx/L,dy/L
    wl['p']=[[p[0][0]-ux*ex[0],p[0][1]-uy*ex[0]],[p[1][0]+ux*ex[1],p[1][1]+uy*ex[1]]]
EXTRA=globals().get('EXTRA',[])
for (p0,p1,th) in EXTRA: walls.append(dict(p=[list(p0),list(p1)],t=th,ax='x',a=None,b=None))
# geometry check
inner=outL.buffer(-F,join_style=2)
wpolys=[]
for wl in walls:
    if wl['t']>0: wpolys.append(LineString(wl['p']).buffer(wl['t']/2,cap_style=2,join_style=2))
WU=unary_union(wpolys)
free=inner.difference(WU)
for c in coresolid: free=free.difference(c)
# zero-thickness splits
zl=[LineString(wl['p']) for wl in walls if wl['t']==0]
if zl:
    from shapely.ops import split
    for z in zl:
        free=unary_union([g for g in (split(free,z.buffer(0.0).boundary if False else z).geoms)]) if False else free
faces=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
# split faces by zero lines
from shapely.ops import polygonize
if zl:
    ZU=unary_union(zl)
    nf=[]
    for f in faces:
        if f.intersects(ZU):
            parts=[g for g in polygonize(unary_union([f.boundary,ZU.intersection(f.buffer(1e-6))])) if f.buffer(1e-6).contains(g.representative_point())]
            nf+=parts
        else: nf.append(f)
    faces=nf
labels=[]
for rid,r in R.items():
    if r['type']=='core': continue
    rc=r['lab'] or ((r['rects'][0][0]+r['rects'][0][2])/2,(r['rects'][0][1]+r['rects'][0][3])/2)
    bx=box(*r['rects'][0]).intersection(inner)
    if r['lab'] is None:
        rc=(bx.centroid.x,bx.centroid.y)
        if not bx.buffer(-0.3).contains(Point(rc)): rc=bx.representative_point().coords[0]
    labels.append((rid,rc))
area={}; ua=defaultdict(float); used=set()
for rid,rc in labels:
    hit=[i for i,f in enumerate(faces) if f.contains(Point(rc))]
    if len(hit)!=1: print('LABEL PROBLEM',rid,rc,hit); continue
    if hit[0] in used: print('DUP FACE',rid)
    used.add(hit[0]); f=faces[hit[0]]; area[rid]=f.area
    r=R[rid]
    if r['unit'] is not None and r['type']!='balcony': ua[r['unit']]+=f.area
for i,f in enumerate(faces):
    if i not in used and f.area>0.01: print('UNLABELLED face',round(f.area,3),f.representative_point())
prog={p['unit_index']:p['net_area'] for p in P['programme']}
for u in sorted(ua): print('unit',u,round(ua[u],1),prog[u],round(ua[u]/prog[u],3))
if '-v' in sys.argv:
    for rid in area: print(rid,R[rid]['type'],round(area[rid],2))
for i,c in enumerate(cores):
    ov=Polygon(c.exterior).difference(WU).intersection(inner)
    if ov.area>1e-4 and P['cores'][i]['type']=='shaft': print('SHAFT not covered',i,ov.area)
corr=sum(area[r] for r in area if R[r]['type']=='corridor' and R[r]['unit'] is None)
print('public corr',corr)
# doors
dout=[]
for (a,b,pos,wd,kind) in DOORS:
    cand=[wl for wl in walls if {wl['a'],wl['b']}=={a,b}]
    if not cand: print('NO WALL for door',a,b); continue
    best=None
    for wl in cand:
        (x0,y0),(x1,y1)=wl['p']
        if wl['ax']=='u':
            lo,hi=min(y0,y1),max(y0,y1); c=x0
        else:
            lo,hi=min(x0,x1),max(x0,x1); c=y0
        pp=pos if pos is not None else (lo+hi)/2
        if lo+wd/2-1e-6<=pp<=hi-wd/2+1e-6: best=(wl,c,pp)
    if best is None: print('DOOR does not fit',a,b,pos,[ (wl['p']) for wl in cand]); continue
    wl,c,pp=best
    at=(c,pp) if wl['ax']=='u' else (pp,c)
    band=LineString(wl['p']).buffer(wl['t']/2,cap_style=2)
    for cs in coresolid: band=band.difference(cs)
    perp=LineString([(c-1,pp),(c+1,pp)]) if wl['ax']=='u' else LineString([(pp,c-1),(pp,c+1)])
    seg=perp.intersection(band)
    if not seg.is_empty and seg.geom_type=='LineString':
        m=seg.interpolate(0.5,normalized=True); at=(m.x,m.y)
    dout.append(dict(at=list(toG(at)),width=wd,kind=kind))
out=dict(facade=F,
  walls=[dict(path=[list(toG(p)) for p in wl['p']],thickness=wl['t']) for wl in walls],
  labels=[dict(at=list(toG(rc)),type=R[rid]['type'],**({'unit':R[rid]['unit']} if R[rid]['unit'] is not None else {})) for rid,rc in labels],
  doors=dout)
json.dump(out,open('layout.json','w'))
print('walls',len(walls),'doors',len(dout))
# plot
try:
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    fig,ax=plt.subplots(figsize=(8,26))
    ax.plot(*outL.exterior.xy,'k')
    for f in faces:
        ax.fill(*f.exterior.xy,alpha=0.3)
    for c in coresolid: ax.fill(*c.exterior.xy,color='gray')
    for wp in wpolys: 
        if wp.geom_type=='Polygon': ax.fill(*wp.exterior.xy,color='k')
    for rid,rc in labels: ax.text(rc[0],rc[1],f"{rid}\n{area.get(rid,0):.1f}",fontsize=6,ha='center')
    for (a,b,pos,wd,kind) in DOORS: pass
    for d in dout:
        p=toL(d['at']); ax.plot(p[0],p[1],'ro',ms=3)
    ax.set_aspect('equal'); plt.savefig('plan.png',dpi=80,bbox_inches='tight')
except Exception as e: print('plot',e)
