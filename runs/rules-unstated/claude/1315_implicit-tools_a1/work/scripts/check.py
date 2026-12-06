import json,sys,math
sys.path.insert(0,'/home/agent/work/scripts')
from common import *
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from shapely.ops import split
L=json.load(open(sys.argv[1] if len(sys.argv)>1 else '/home/agent/work/layout.json'))
fac=L['facade']
inner=OUT.buffer(-fac,join_style=2)
bands=[]; zero=[]
for w in L['walls']:
    ln=LineString(w['path'])
    if w['thickness']>0: bands.append(ln.buffer(w['thickness']/2,cap_style=3,join_style=2))
    else: zero.append(ln)
WB=unary_union(bands)
free=inner.difference(WB).difference(unary_union(CORES))
# split by zero lines
polys=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
if zero:
    Z=unary_union([z.buffer(0.005) for z in zero])
    np_=[]
    for p in polys:
        r=p.difference(Z)
        np_+= list(r.geoms) if r.geom_type=='MultiPolygon' else [r]
    polys=np_
polys=[p for p in polys if p.area>0.01]
# assign labels
sp=[]
lab_of={}
for i,lb in enumerate(L['labels']):
    pt=Point(lb['at'])
    hit=[j for j,p in enumerate(polys) if p.contains(pt)]
    if not hit: print('LABEL NOT IN SPACE',lb); continue
    j=hit[0]
    if j in lab_of: print('TWO LABELS IN ONE SPACE',lb,L['labels'][lab_of[j]])
    lab_of[j]=i
unl=[(round(p.area,2),[round(c,1) for c in p.representative_point().coords[0]]) for j,p in enumerate(polys) if j not in lab_of]
print('unlabelled spaces:',sorted(unl,reverse=True)[:15], 'sum',round(sum(a for a,_ in unl),2))
units={}
rooms=[]
for j,i in lab_of.items():
    lb=L['labels'][i]; p=polys[j]
    u=lb.get('unit',-1)
    units.setdefault(u,[]).append((lb['type'],round(p.area,2)))
    rooms.append((j,lb,p))
prog={p['unit_index']:p for p in d['programme']}
for u in sorted(units):
    tot=sum(a for t,a in units[u])
    tgt=prog[u]['net_area'] if u in prog else 0
    print(u, prog.get(u,{}).get('rooms'),'net',round(tot,1),'target',tgt, sorted(units[u]))
# coverage
covered=unary_union([p for j,i,p in [(j,0,polys[j]) for j in lab_of]]+[WB.intersection(OUT),OUT.difference(inner)]+CORES)
print('coverage',round(covered.area/OUT.area*100,2))
# walls touching cores
for k,c in enumerate(CORES):
    ov=c.intersection(WB).area
    if ov>0.001: print('wall overlaps core',k,round(ov,3))
# rooms touching cores
for j,lb,p in rooms:
    for k,c in enumerate(CORES):
        if p.distance(c)<0.01: print('ROOM TOUCHES CORE',lb,k)
# inter-unit separation
for a in range(len(rooms)):
    for b in range(a+1,len(rooms)):
        ja,la,pa=rooms[a]; jb,lb_,pb=rooms[b]
        if la.get('unit')!=lb_.get('unit'):
            dd=pa.distance(pb)
            if dd<0.19: print('THIN SEPARATION',la,lb_,round(dd,3))
# doors
wl=[(LineString(w['path']),w['thickness']) for w in L['walls']]
def space_at(pt):
    for j,p in enumerate(polys):
        if p.contains(pt): return j
    for k,c in enumerate(CORES):
        if c.buffer(0.01).contains(pt): return 'core%d'%k
    if not OUT.contains(pt): return 'outside'
    return None
edges=[]
for dr in L['doors']:
    pt=Point(dr['at'])
    best=None
    for ln,t in wl:
        dd=ln.distance(pt)
        if t>0 and dd<=t/2+1e-6 and (best is None or dd<best[0]): best=(dd,ln,t)
    if best is None: print('DOOR NOT IN WALL',dr); continue
    _,ln,t=best
    s=ln.project(pt); 
    p1=ln.interpolate(max(0,s-0.05)); p2=ln.interpolate(min(ln.length,s+0.05))
    dx,dy=p2.x-p1.x,p2.y-p1.y; n=math.hypot(dx,dy); dx/=n; dy/=n
    nx,ny=-dy,dx
    sides=[]
    for sg in (1,-1):
        res=[]
        for off in (-dr['width']/2+0.05,0,dr['width']/2-0.05):
            q=Point(pt.x+dx*off+sg*nx*(t/2+0.08),pt.y+dy*off+sg*ny*(t/2+0.08))
            res.append(space_at(q))
        sides.append(res)
    a=sides[0][1]; b=sides[1][1]
    ok= len(set(sides[0]))==1 and len(set(sides[1]))==1
    # check door fits wall segment
    if s-dr['width']/2< -0.01 or s+dr['width']/2>ln.length+0.01: print('door exceeds wall length',dr)
    def nm(x):
        if isinstance(x,int) and x in lab_of:
            lb=L['labels'][lab_of[x]]; return '%s:%s'%(lb.get('unit','P'),lb['type'])
        return str(x)
    if not ok: print('DOOR SIDES MIXED',dr,[[nm(x) for x in s_] for s_ in sides])
    edges.append((a,b,dr))
# connectivity per unit
import collections
adj=collections.defaultdict(set)
for a,b,dr in edges: adj[a].add(b); adj[b].add(a)
# zero-wall adjacency
for j1,lb1,p1 in rooms:
    for j2,lb2,p2 in rooms:
        if j1<j2 and lb1.get('unit')==lb2.get('unit') and p1.distance(p2)<0.02:
            # check shared boundary length via zero lines
            if p1.buffer(0.02).intersection(p2.buffer(0.02)).area>0.02:
                adj[j1].add(j2); adj[j2].add(j1)
for u in sorted(units):
    if u==-1: continue
    rs=[j for j,lb,p in rooms if lb.get('unit')==u]
    starts=[j for j in rs if any(isinstance(x,str) and x.startswith('core') or (isinstance(x,int) and x in lab_of and 'unit' not in L['labels'][lab_of[x]]) for x in adj[j])]
    seen=set(starts); st=list(starts)
    while st:
        x=st.pop()
        for y in adj[x]:
            if y in rs and y not in seen: seen.add(y); st.append(y)
    miss=[L['labels'][lab_of[j]]['type'] for j in rs if j not in seen]
    print('unit',u,'entr',len(starts),'unreached',miss)
# plot
fig,ax=plt.subplots(figsize=(22,22))
for g in (WB.geoms if WB.geom_type=='MultiPolygon' else [WB]):
    x,y=g.exterior.xy; ax.fill(x,y,color='#333')

cols=dict(living='#f4d03f',dining='#f7dc6f',kitchen='#e67e22',bedroom='#85c1e9',bathroom='#76d7c4',corridor='#d5dbdb',storeroom='#a569bd',balcony='#abebc6')
for j,lb,p in rooms:
    for g in (p.geoms if p.geom_type=='MultiPolygon' else [p]):
        x,y=g.exterior.xy; ax.fill(x,y,color=cols.get(lb['type'],'w') if 'unit' in lb else '#ffffff',ec='k',lw=0.3)
    c=p.representative_point()
    ax.text(c.x,c.y,clip_on=True,s='%s\n%s %.1f'%(lb.get('unit','P'),lb['type'][:4],p.area),fontsize=8,ha='center')
for j,p in enumerate(polys):
    if j not in lab_of:
        x,y=p.exterior.xy; ax.fill(x,y,color='red',alpha=0.5)
for z in zero:
    x,y=z.xy; ax.plot(x,y,'k:',lw=0.8)
for c in CORES:
    x,y=c.exterior.xy; ax.fill(x,y,color='#999')
x,y=OUT.exterior.xy; ax.plot(x,y,'k',lw=1)
for dr in L['doors']:
    ax.plot(*dr['at'],'o',color='g' if dr['kind']=='room' else 'r',ms=6)
ax.set_aspect('equal')
import os
box_=os.environ.get('BOX')
if box_:
    x0,x1,y0,y1=map(float,box_.split(',')); ax.set_xlim(x0,x1); ax.set_ylim(y0,y1)
plt.savefig(os.environ.get('PNG','/home/agent/work/plan.png'),dpi=int(os.environ.get('DPI','55')),bbox_inches='tight')
