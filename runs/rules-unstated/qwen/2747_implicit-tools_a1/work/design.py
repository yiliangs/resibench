import json, math
import numpy as np
from shapely.geometry import Polygon, MultiPolygon, Point, LineString
from shapely.ops import unary_union
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
d = np.array([10.08-17.9, 25.83-11.39]); d=d/np.linalg.norm(d)
u=d; v=np.array([u[1],-u[0]])
M=np.vstack([u,v])
def st(p): return np.array(p)@M.T
def xyv(sv): return np.asarray(sv)@M
def xy(s,t): return xyv([s,t])

FAC=0.25
inner=outline.buffer(-FAC,join_style=2)
cores=unary_union([Polygon(c['polygon']) for c in data['cores']])
inner_st=Polygon([st(q) for q in inner.exterior.coords],
                 [[st(q) for q in h.coords] for h in inner.interiors])

# clip a facade-reaching endpoint: move it to 0.06 inside outline along wall dir
def clip_end(pxy, toward):
    pxy=np.array(pxy); toward=np.array(toward)
    dirv=toward-pxy; dirv=dirv/np.linalg.norm(dirv)
    # march from pxy toward interior until inside outline, then we want endpoint just inside outline
    # find boundary crossing between pxy (outside) and toward (inside)
    if outline.contains(Point(pxy)):
        return pxy  # already inside; leave
    ls=LineString([pxy, toward])
    inter=ls.intersection(outline.exterior)
    if inter.is_empty: return pxy
    pts=list(getattr(inter,'geoms',[inter]))
    bp=min(pts,key=lambda g:Point(g).distance(Point(pxy)))
    b=np.array([bp.x,bp.y])
    return b+dirv*0.06

walls=[];labels=[];doors=[]
def addwall(path_st,th,facade_ends=()):
    p=xyv(path_st)
    p=[list(q) for q in p]
    n=len(p)
    for idx in facade_ends:
        j=idx if idx>=0 else n+idx
        toward=p[1] if j==0 else p[-2]
        p[j]=list(clip_end(p[j],toward))
    walls.append({"path":[[round(q[0],2),round(q[1],2)] for q in p],"thickness":th})
def vw(s,t0,t1,th=0.10,facade=None):
    # constant s; facade end 'low' (t0) or 'high' (t1)
    fe=(0,) if facade=='low' else ((-1,) if facade=='high' else ())
    addwall([[s,t0],[s,t1]],th,fe)
def hw(t,s0,s1,th=0.10,facade=None):
    fe=(0,) if facade=='low' else ((-1,) if facade=='high' else ())
    addwall([[s0,t],[s1,t]],th,fe)
def lab(s,t,typ,unit=None):
    q=xy(s,t);L={"at":[round(q[0],2),round(q[1],2)],"type":typ}
    if unit is not None:L["unit"]=unit
    labels.append(L)
def door(s,t,width,kind,axis):
    q=xy(s,t);doors.append({"at":[round(q[0],2),round(q[1],2)],"width":width,"kind":kind})

TWC=21.164; TEC=22.58
# corridor public extensions
CB0=-3.00; CT1=24.00
# ---- corridor demising ----
hw(TWC,CB0,CT1,0.15)            # west corridor wall
hw(TEC,CB0,CT1,0.15)            # east corridor wall
vw(CB0,TWC,TEC,0.15)            # bottom spur close
vw(CT1,TWC,TEC,0.15)            # top spur close
hw(TEC,-8.20,CB0,0.15)          # U1 L north (vs U3)
hw(TEC,CT1,27.70,0.15)          # U2 L north (vs U4)
lab(0.1,21.9,'corridor')        # bottom public spur
lab(20.0,21.9,'corridor')       # top public spur
# unit-unit west
for s in [5.0,16.0,20.2]: vw(s,13.0,TWC,0.15,facade='low')
# unit-unit east U3/U0
vw(3.5,TEC,30.0,0.15,facade='high')
# stair core walls
addwall([[5.956,22.581],[8.454,22.797],[8.557,24.581],[8.683,27.162]],0.15)  # U0 east
addwall([[13.388,22.569],[10.943,22.757],[10.843,24.602],[10.724,27.153]],0.15) # stair east edge (pocket west)
vw(10.724,27.153,30.0,0.15,facade='high')   # pocket north-piece west
addwall([[8.683,27.162],[10.724,27.153]],0.15) # stair top
vw(13.4,TEC,30.0,0.15,facade='high')        # U4 west wall (pocket east)
lab(12.1,25.0,'corridor')                   # public lobby pocket
lab(12.1,27.9,'corridor')                   # pocket north piece
door(12.0,TEC,1.2,'room',[1,0])             # pocket opens to stair core strip

WM=19.30; EM=24.60
# ================= U1 (4.5,87) s -8.09..5.0 + L =================
hw(WM,-8.20,1.2,0.10)
vw(-5.0,13.0,WM,0.10,facade='low')
vw(-1.9,13.0,WM,0.10,facade='low')
vw(1.2,13.0,WM,0.10,facade='low')      # B3|living
vw(1.2,WM,TWC,0.0)                      # kitchen|living open
vw(-6.0,WM,TWC,0.10)
vw(-0.9,WM,TWC,0.10)
vw(-6.0,TWC,TEC,0.10)
vw(-4.5,TWC,TEC,0.10)
hw(TWC,-6.0,-4.5,0.10)
lab(-6.6,17.0,'bedroom',1);lab(-3.5,17.0,'bedroom',1);lab(-0.4,17.0,'bedroom',1)
lab(3.2,17.0,'living',1);lab(0.15,20.2,'kitchen',1)
lab(-7.0,20.9,'bathroom',1);lab(-5.25,21.9,'storeroom',1);lab(-3.5,20.6,'corridor',1)
door(-1.0,TWC,1.0,'entrance',[1,0])
door(-5.5,WM,0.8,'room',[1,0]);door(-3.5,WM,0.8,'room',[1,0]);door(-1.4,WM,0.8,'room',[1,0])
door(-0.9,20.2,0.8,'room',[1,0]);door(-6.0,20.2,0.8,'room',[1,0]);door(-5.25,TWC,0.8,'room',[1,0])
# ================= U6 (3.5,65) s 5.0..16.0 =================
hw(WM,5.0,12.4,0.10)
vw(8.6,13.0,WM,0.10,facade='low')
vw(12.4,13.0,WM,0.10,facade='low')
vw(12.4,WM,TWC,0.0)
vw(7.3,WM,TWC,0.10)
vw(10.0,WM,TWC,0.10)
lab(6.8,17.0,'bedroom',6);lab(10.5,17.0,'bedroom',6);lab(14.2,17.5,'living',6)
lab(11.2,20.2,'kitchen',6);lab(6.0,20.2,'bathroom',6);lab(8.5,20.2,'corridor',6)
door(8.0,TWC,1.0,'entrance',[1,0])
door(8.0,WM,0.8,'room',[1,0]);door(9.8,WM,0.8,'room',[1,0])
door(10.0,20.2,0.8,'room',[1,0]);door(7.3,20.2,0.8,'room',[1,0])
# ================= U5 (1.5,27) s 16.0..20.4 =================
hw(WM,16.0,18.6,0.0)
vw(18.6,13.0,TWC,0.10,facade='low')
hw(17.8,18.6,20.4,0.10)
lab(17.3,17.0,'living',5);lab(17.3,20.2,'kitchen',5)
lab(19.4,16.5,'bathroom',5);lab(19.4,19.5,'corridor',5)
door(19.5,TWC,1.0,'entrance',[1,0])
door(18.6,20.2,0.8,'room',[1,0]);door(19.4,17.8,0.8,'room',[1,0])
# ================= U2 (2.5,45) s 20.4..27.56 + L =================
hw(WM,20.2,23.4,0.10)
vw(23.4,13.0,WM,0.10,facade='low')
vw(23.4,WM,TWC,0.10)
vw(22.2,WM,TWC,0.10)
vw(24.6,TWC,TEC,0.10)
hw(TWC,24.6,27.70,0.10)
hw(WM,23.4,27.70,0.0)
lab(21.8,17.0,'bedroom',2);lab(25.6,17.5,'living',2);lab(25.6,20.2,'kitchen',2)
lab(21.2,20.2,'bathroom',2);lab(22.8,20.6,'corridor',2)
lab(26.0,21.9,'storeroom',2)
door(22.8,TWC,1.0,'entrance',[1,0])
door(22.8,WM,0.8,'room',[1,0]);door(23.4,20.2,0.9,'room',[0,1]);door(22.2,20.2,0.8,'room',[1,0])
door(24.6,21.9,0.8,'room',[1,0])
# ================= U3 (3.5,65) east s -8.09..3.2 =================
hw(EM,-8.20,0.4,0.10)
vw(-3.8,EM,30.0,0.10,facade='high')
vw(0.4,TEC,30.0,0.10,facade='high')
vw(-6.0,TEC,EM,0.10)
vw(-1.5,TEC,EM,0.10)
lab(-6.0,26.6,'bedroom',3);lab(-1.7,26.6,'bedroom',3);lab(1.9,26.0,'living',3)
lab(-0.5,23.6,'kitchen',3);lab(-7.0,23.6,'bathroom',3);lab(-4.7,23.6,'corridor',3)
door(-2.0,TEC,1.0,'entrance',[1,0])
door(-5.0,EM,0.8,'room',[1,0]);door(-3.4,EM,0.8,'room',[1,0]);door(0.4,23.6,0.9,'room',[0,1])
door(-1.5,23.6,0.8,'room',[1,0]);door(-6.0,23.6,0.8,'room',[1,0])
# ================= U0 (1.5,27) east s 3.7..stair =================
hw(EM,3.5,6.4,0.0)
vw(6.4,TEC,30.0,0.10,facade='high')
hw(EM,6.4,8.7,0.10)
hw(26.2,6.4,8.7,0.10)
lab(4.8,26.6,'living',0);lab(4.8,23.6,'kitchen',0)
lab(7.4,27.3,'bathroom',0);lab(7.4,25.3,'storeroom',0);lab(7.4,23.6,'corridor',0)
door(4.5,TEC,1.0,'entrance',[1,0])
door(6.4,23.6,0.8,'room',[1,0]);door(7.4,EM,0.8,'room',[1,0]);door(7.4,26.2,0.8,'room',[1,0])
# ================= U4 (4.5,82) east s 13.4..27.56 =================
hw(24.2,13.4,23.6,0.10)
vw(16.9,24.2,30.0,0.10,facade='high')
vw(20.2,24.2,30.0,0.10,facade='high')
vw(23.6,TEC,30.0,0.10,facade='high')
vw(15.8,TEC,24.2,0.10)
hw(EM,23.6,27.70,0.0)
lab(15.2,26.6,'bedroom',4);lab(18.5,26.6,'bedroom',4);lab(21.9,26.6,'bedroom',4)
lab(25.6,26.0,'living',4);lab(24.6,23.6,'kitchen',4)
lab(14.6,23.4,'bathroom',4);lab(19.0,23.6,'corridor',4)
door(18.6,TEC,1.0,'entrance',[1,0])
door(16.3,24.2,0.8,'room',[1,0]);door(18.5,24.2,0.8,'room',[1,0]);door(21.9,24.2,0.8,'room',[1,0])
door(23.6,23.6,0.9,'room',[0,1]);door(15.8,23.6,0.8,'room',[1,0])

out={"facade":FAC,"walls":walls,"labels":labels,"doors":doors}
json.dump(out,open('/home/agent/work/layout.json','w'))
print('walls',len(walls),'labels',len(labels),'doors',len(doors))

# ===== CHECKER: areas from wall-only decomposition =====
wb=unary_union([LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=1) for w in walls if w['thickness']>0])
sp=inner.difference(wb).difference(cores)
parts=[p for p in getattr(sp,'geoms',[sp]) if p.area>0.02]
from collections import defaultdict
ua=defaultdict(float);unlab=[];labmap={}
for i,p in enumerate(parts):
    f=None
    for L in labels:
        if p.contains(Point(L['at'])):f=L;break
    if f is None:unlab.append((round(p.area,2),tuple(round(x,1) for x in st(p.representative_point().coords[0]))))
    else:
        labmap[i]=f
        if 'unit' in f:ua[f['unit']]+=p.area
print('spaces',len(parts),'UNLABELED',unlab)
tg={0:27,1:87,2:45,3:65,4:82,5:27,6:65}
for uu in sorted(tg):print('unit',uu,'%.2f'%ua[uu],'tgt',tg[uu],'diff %+.2f'%(ua[uu]-tg[uu]))
print('sum %.2f'%sum(ua.values()))
cov=unary_union(parts+[cores,wb,outline.difference(inner)])
print('coverage %.4f'%(cov.area/outline.area))

# ===== connectivity with doors =====
cuts=[]
for dr in doors:
    pt=Point(dr['at']);best=None;bd=1e9
    for w in walls:
        ls=LineString(w['path']);dd=ls.distance(pt)
        if dd<bd:bd=dd;best=w
    ls=LineString(best['path']);pr=ls.project(pt)
    p0=ls.interpolate(max(0,pr-0.05));p1=ls.interpolate(min(ls.length,pr+0.05))
    tan=np.array([p1.x-p0.x,p1.y-p0.y]);tan=tan/np.linalg.norm(tan);nrm=np.array([-tan[1],tan[0]])
    c=np.array(dr['at']);hw2=dr['width']/2;ht=best['thickness']/2+0.03
    cuts.append(Polygon([c-tan*hw2-nrm*ht,c+tan*hw2-nrm*ht,c+tan*hw2+nrm*ht,c-tan*hw2+nrm*ht]))
ob=wb.difference(unary_union(cuts))
sp2=inner.difference(ob).difference(cores)
parts2=[p for p in getattr(sp2,'geoms',[sp2]) if p.area>0.02]
print('connected components (with doors):',len(parts2))

# ===== render =====
fig,ax=plt.subplots(figsize=(22,8))
def pg(g,fc,ec,a=1.0):
    for poly in getattr(g,'geoms',[g]):
        if poly.geom_type!='Polygon':continue
        xs,ys=poly.exterior.xy;ax.fill(xs,ys,fc=fc,ec=ec,alpha=a,lw=0.4)
        for h in poly.interiors:hx,hy=h.xy;ax.fill(hx,hy,fc='white',ec=ec,lw=0.4)
pg(inner_st,'white','#333')
cores_st=Polygon() if cores.is_empty else unary_union([Polygon([st(q) for q in g.exterior.coords],[[st(q) for q in h.coords] for h in g.interiors]) for g in getattr(cores,'geoms',[cores])])
pg(cores_st,'#888','#333')
for i,p in enumerate(parts):
    pst=Polygon([st(q) for q in p.exterior.coords],[[st(q) for q in h.coords] for h in p.interiors])
    f=labmap.get(i)
    col='#eee' if f is None else ('#ffd' if 'unit' not in f else plt.cm.tab10(f['unit']/10))
    pg(pst,col,'#369',0.8)
    c=st(p.representative_point().coords[0])
    ax.text(c[0],c[1],(f['type'][:4]+str(f.get('unit',''))) if f else '?',fontsize=6,ha='center')
for w in walls:
    ps=[st(q) for q in w['path']];ax.plot([q[0] for q in ps],[q[1] for q in ps],'k-',lw=max(0.4,w['thickness']*7))
for dr in doors:
    c=st(dr['at']);ax.plot(c[0],c[1],'g^',ms=3)
ax.set_aspect('equal');ax.grid(alpha=0.3);ax.set_xticks(range(-9,30));ax.set_yticks(range(13,30))
plt.tight_layout();plt.savefig('/home/agent/work/plan.png',dpi=110)
print('rendered')
