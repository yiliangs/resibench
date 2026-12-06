import json, re, math, sys
import numpy as np
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union, polygonize

txt = open('/home/agent/work/prompt.md').read()
data = json.loads(re.search(r'```json\n(.*?)\n```', txt, re.S).group(1))
outline = Polygon(data['outline'])
A = np.array([6.97, 0.07]); B = np.array([0.16, 14.94])
C = np.array([37.02, 35.04]); D = np.array([46.38, 15.00])
Lb = np.linalg.norm(D-A); Lt = np.linalg.norm(C-B)
def fwd(s,t): return (1-t)*(A+(D-A)*(s/Lb))+t*(B+(C-B)*(s/Lt))
def width(s): return np.linalg.norm(fwd(s,1)-fwd(s,0))
def W(s,t):
    p=fwd(s,t); return (round(float(p[0]),2), round(float(p[1]),2))
def poly_st(pts): return Polygon([fwd(s,t) for s,t in pts])

FAC = float(sys.argv[1]) if len(sys.argv)>1 else 0.25
U1E = float(sys.argv[2]) if len(sys.argv)>2 else 15.0
cores=[Polygon(c['polygon']) for c in data['cores']]
coreU=unary_union(cores)
inner=outline.buffer(-FAC,join_style=2)
N=0.66; S=0.60
cells=[]
def cell(s0,s1,t0,t1,sid,unit,typ): cells.append(dict(s0=s0,s1=s1,t0=t0,t1=t1,sid=sid,unit=unit,typ=typ))

# public
cell(2.0,6.2,S,N,'pub',None,'corridor')
cell(6.2,8.28,0.30,N,'pub',None,'corridor')
cell(8.28,10.91,0.5432,N,'pub',None,'corridor')
cell(10.91,27.28,S,N,'pub',None,'corridor')
cell(27.28,28.65,0.5366,N,'pub',None,'corridor')
cell(28.65,39.04,0.5676,N,'pub',None,'corridor')
cell(39.04,42.0,S,N,'pub',None,'corridor')
cell(33.5,42.0,N,1.0,'pub',None,'corridor')
cell(39.5,42.0,0.0,S,'pub',None,'corridor')   # SE annex

# UNIT 1 west wrap
cell(0,3.1,0,0.30,'u1_bed1',1,'bedroom')
cell(3.1,6.2,0,0.30,'u1_bed2',1,'bedroom')
cell(0,2.0,0.30,0.66,'u1_hall',1,'corridor')
cell(2.0,6.2,0.30,0.44,'u1_hall',1,'corridor')
cell(2.0,4.0,0.44,S,'u1_stor',1,'storeroom')
cell(4.0,6.2,0.44,S,'u1_bath2',1,'bathroom')
cell(0,5.0,N,1.0,'u1_living',1,'living')
cell(5.0,8.0,0.82,1.0,'u1_kitchen',1,'kitchen')
cell(5.0,8.0,N,0.82,'u1_dining',1,'dining')
cell(8.0,11.3,N,1.0,'u1_bed3',1,'bedroom')
cell(11.3,U1E,0.83,1.0,'u1_bath',1,'bathroom')
cell(11.3,U1E,N,0.83,'u1_wc',1,'bathroom')
cell(6.2,10.91,0.0,0.099,'u1_stor2',1,'storeroom')

# UNIT 0 south
u0w,u0e=10.91,20.3
cell(u0w,14.2,0,0.34,'u0_bed1',0,'bedroom')
cell(14.2,17.0,0,0.34,'u0_bed2',0,'bedroom')
cell(17.0,u0e,0,0.48,'u0_living',0,'living')
cell(17.0,u0e,0.48,S,'u0_kitchen',0,'kitchen')
cell(u0w,12.6,0.48,S,'u0_bath',0,'bathroom')
cell(12.6,14.2,0.48,S,'u0_stor',0,'storeroom')
cell(u0w,17.0,0.34,0.48,'u0_hall',0,'corridor')
cell(14.2,17.0,0.48,S,'u0_hall',0,'corridor')

# UNIT 4 south
u4w,u4e=20.3,31.0
cell(u4w,24.0,0,0.34,'u4_bed1',4,'bedroom')
cell(24.0,27.0,0,0.34,'u4_bed2',4,'bedroom')
cell(27.0,u4e,0,0.34,'u4_living',4,'living')
cell(27.0,u4e,0.34,S,'u4_kitchen',4,'kitchen')
cell(u4w,22.5,0.48,S,'u4_bath',4,'bathroom')
cell(22.5,24.0,0.48,S,'u4_stor',4,'storeroom')
cell(u4w,27.0,0.34,0.48,'u4_hall',4,'corridor')
cell(24.0,27.0,0.48,S,'u4_hall',4,'corridor')

# UNIT 2 south-east
u2w,u2e=31.0,39.5
cell(u2w,34.0,0,0.30,'u2_bed1',2,'bedroom')
cell(34.0,u2e,0,0.30,'u2_living',2,'living')
cell(34.0,u2e,0.30,S,'u2_kitchen',2,'kitchen')
cell(u2w,32.5,0.30,S,'u2_bath',2,'bathroom')
cell(32.5,34.0,0.30,S,'u2_hall',2,'corridor')

# UNIT 3 north
u3w,u3e=U1E,33.5
cell(31.7,33.5,N,0.72,'u3_bath',3,'bathroom')
cell(30.1,31.7,N,0.72,'u3_stor',3,'storeroom')
cell(u3w,30.1,N,0.72,'u3_hall',3,'corridor')
cell(u3w,u3w+4.5,0.72,1.0,'u3_bed1',3,'bedroom')
cell(u3w+4.5,u3w+9.0,0.72,1.0,'u3_bed2',3,'bedroom')
cell(u3w+9.0,30.1,0.72,1.0,'u3_living',3,'living')
cell(30.1,33.5,0.72,1.0,'u3_kitchen',3,'kitchen')

free0=inner.difference(coreU)
for c in cells:
    c['poly']=poly_st([(c['s0'],c['t0']),(c['s1'],c['t0']),(c['s1'],c['t1']),(c['s0'],c['t1'])]).intersection(free0)
OPEN={('u1_kitchen','u1_dining'),('u1_dining','u1_kitchen'),
      ('u0_kitchen','u0_living'),('u0_living','u0_kitchen'),
      ('u4_kitchen','u4_living'),('u4_living','u4_kitchen'),
      ('u2_kitchen','u2_living'),('u2_living','u2_kitchen'),
      ('u3_kitchen','u3_living'),('u3_living','u3_kitchen')}
spaces={}
for c in cells: spaces.setdefault(c['sid'],[]).append(c)
spoly={sid:unary_union([c['poly'] for c in cs]) for sid,cs in spaces.items()}
sunit={sid:cs[0]['unit'] for sid,cs in spaces.items()}
wallmap={}
def add_wall(p0,p1,th):
    if p0==p1: return
    key=tuple(sorted([p0,p1]))
    wallmap[key]=max(wallmap.get(key,0),th)
def space_at(pt):
    for sid,P in spoly.items():
        if P.covers(pt): return sid
    return None
EPS=0.03
for sid,P in spoly.items():
    polys=[P] if P.geom_type=='Polygon' else list(P.geoms)
    for PP in polys:
        coords=list(PP.exterior.coords)
        for i in range(len(coords)-1):
            p0=np.array(coords[i]); p1=np.array(coords[i+1])
            d=p1-p0; L=np.linalg.norm(d)
            if L<0.05: continue
            n=np.array([-d[1],d[0]])/L
            if PP.covers(Point((p0+p1)/2+n*EPS)): n=-n
            NS=max(2,int(L/0.25))
            runs=[]
            for k in range(NS):
                f0=k/NS; f1=(k+1)/NS; fm=(f0+f1)/2
                mp=p0+d*fm; out=Point(mp+n*EPS)
                if not outline.covers(out): cat=('facade',None)
                elif coreU.covers(out): cat=('core',None)
                elif not inner.covers(out): cat=('facade',None)
                else:
                    nb=space_at(out)
                    if nb==sid: cat=('same',None)
                    elif nb is None: cat=('wall',0.15)
                    elif (sid,nb) in OPEN: cat=('open',0.0)
                    elif sunit[sid]==sunit[nb] and sunit[sid] is not None: cat=('wall',0.12)
                    else: cat=('wall',0.15)
                if runs and runs[-1][0]==cat: runs[-1][2]=f1
                else: runs.append([cat,f0,f1])
            for cat,f0,f1 in runs:
                if cat[0] in ('facade','same'): continue
                q0=p0+d*f0; q1=p0+d*f1
                if cat[0]=='core':
                    q0=q0-n*0.075; q1=q1-n*0.075; th=0.15
                else: th=cat[1]
                add_wall((round(q0[0],2),round(q0[1],2)),(round(q1[0],2),round(q1[1],2)),th)
walls=[{'path':[list(k[0]),list(k[1])],'thickness':th} for k,th in wallmap.items()]
# nudge any wall that clips a core outward so cores stay clear
for w in walls:
    if w['thickness']==0: continue
    b=LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2)
    hit=[c for c in cores if b.intersection(c).area>0.01]
    if hit:
        c=max(hit,key=lambda c:b.intersection(c).area)
        p0=np.array(w['path'][0]);p1=np.array(w['path'][-1])
        d=p1-p0;L=np.linalg.norm(d)
        if L<1e-6: continue
        n=np.array([-d[1],d[0]])/L
        cen=c.centroid;mid=(p0+p1)/2
        if np.dot(n,np.array([cen.x,cen.y])-mid)>0: n=-n
        w['path']=[[round(p0[0]+n[0]*0.16,2),round(p0[1]+n[1]*0.16,2)],
                   [round(p1[0]+n[0]*0.16,2),round(p1[1]+n[1]*0.16,2)]]

doors=[]
def door(s,t,w,kind): doors.append({'at':list(W(s,t)),'width':w,'kind':kind})
door(16.0,S,1.0,'entrance')
door(25.0,S,1.0,'entrance')
door(33.2,0.434,1.0,'entrance')   # u2 -> staircase0
door((u3w+30.1)/2,N,1.0,'entrance')
door(2.0,0.63,1.0,'entrance')   # u1 strip -> pub
door(1.5,0.30,0.8,'room')
door(4.5,0.30,0.8,'room')
door(3.0,0.44,0.8,'room')
door(5.0,0.44,0.8,'room')
door(1.0,0.66,0.9,'room')       # strip->living
door(5.0,0.90,0.8,'room')       # living->kitchen
door(5.0,0.74,0.8,'room')       # living->dining
door(8.0,0.74,0.8,'room')       # dining->bed3
door(11.3,0.90,0.8,'room')      # bed3->bath
door(11.3,0.74,0.8,'room')      # bed3->wc
door(6.2,0.05,0.8,'room')       # bed2->stor2
door(12.5,0.34,0.8,'room')
door(15.5,0.34,0.8,'room')
door(17.0,0.41,0.8,'room')
door(11.8,0.48,0.8,'room')
door(13.4,0.48,0.8,'room')
door(17.0,0.54,0.8,'room')   # u0 hall->kitchen
door(22.5,0.34,0.8,'room')
door(25.5,0.34,0.8,'room')
door(27.0,0.41,0.8,'room')   # u4 hall->kitchen
door(21.7,0.48,0.8,'room')
door(23.2,0.48,0.8,'room')
door(27.0,0.54,0.8,'room')   # u4 hall->kitchen
door(33.2,0.30,0.8,'room')
door(34.0,0.37,0.8,'room')
door(32.5,0.37,0.8,'room')
door(u3w+2.25,0.72,0.8,'room')
door(u3w+6.75,0.72,0.8,'room')
door(u3w+11.0,0.72,0.8,'room')
door(30.1,0.69,0.8,'room')
door(32.0,0.72,0.8,'room')

# labels: one per space at a clear interior point
labels=[]
from shapely.ops import unary_union as uu
spaces={}
for c in cells: spaces.setdefault(c['sid'],[]).append(c)
wallU=uu([LineString(w['path']).buffer(w['thickness']/2+0.02,cap_style=2,join_style=2) for w in walls])
for sid,cs in spaces.items():
    big=max(cs,key=lambda c:c['poly'].area)
    g=big['poly'].intersection(inner).difference(wallU)
    if g.is_empty:
        g=uu([c['poly'] for c in cs]).intersection(inner).difference(wallU)
    if g.is_empty: continue
    p=big['poly'].centroid
    if not g.covers(p): p=g.representative_point()
    labels.append({'at':[round(p.x,2),round(p.y,2)],'type':cs[0]['typ'],**({} if cs[0]['unit'] is None else {'unit':cs[0]['unit']})})

for s,t in [(14,0.63),(24,0.63),(28.7,0.63),(33,0.63),(36,0.63)]:
    labels.append({'at':list(W(s,t)),'type':'corridor'})

out={'facade':FAC,'walls':walls,'labels':labels,'doors':doors}
json.dump(out,open('/home/agent/work/layout.json','w'))
for sid in ['u3_kitchen','u3_living','u3_hall','pub']:
    P=spoly[sid]; print('DBG',sid,'area %.1f'%P.area,'bounds',tuple(round(v,1) for v in P.bounds))
print('DBG n walls',len(walls),'zero',sum(1 for w in walls if w['thickness']==0))

# ================= CHECKER =================
free=inner.difference(coreU)
for w in walls:
    t=w['thickness']/2 if w['thickness']>0 else 0.004
    pp=np.array(w['path'],float)
    d0=pp[0]-pp[1];d0=d0/np.linalg.norm(d0);pp[0]=pp[0]+d0*0.08
    d1=pp[-1]-pp[-2];d1=d1/np.linalg.norm(d1);pp[-1]=pp[-1]+d1*0.08
    free=free.difference(LineString(pp).buffer(t,cap_style=2,join_style=2))
comps=[g for g in (free.geoms if free.geom_type=='MultiPolygon' else [free]) if g.area>0.05]
print('FAC',FAC,'U1E',U1E,'components',len(comps),'free area',round(free.area,1))
labcomps=[]
for lab in labels:
    pt=Point(lab['at'])
    hit=[i for i,c in enumerate(comps) if c.covers(pt)]
    labcomps.append((lab,hit[0] if hit else None))
    if not hit: print('  LABEL NOT IN ANY SPACE',lab)
unit_area={}; comp_unit={}
for lab,ci in labcomps:
    if ci is None: continue
    comp_unit[ci]=lab.get('unit')
    if lab.get('unit') is not None:
        unit_area[lab['unit']]=unit_area.get(lab['unit'],0)+comps[ci].area
targets={0:86,1:115,2:64,3:86,4:86}
for u in sorted(targets):
    a=unit_area.get(u,0); print('unit',u,'net %.1f'%a,'target',targets[u],'err %+.1f%%'%(100*(a-targets[u])/targets[u]))
unlabeled=sum(c.area for i,c in enumerate(comps) if i not in comp_unit)
print('unlabeled area %.1f'%unlabeled, 'pub area %.1f'%sum(comps[i].area for i,u in comp_unit.items() if u is None))
# room counts
from collections import Counter
rc=Counter()
for lab in labels:
    if lab.get('unit') is not None: rc[(lab['unit'],lab['type'])]+=1
for u in sorted(targets):
    print('unit',u,'rooms',dict((t,n) for (uu_,t),n in rc.items() if uu_==u))
# door adjacency / connectivity (ray cast across nearest wall)
adj={i:set() for i in range(len(comps))}
bad=0
def first_comp(p,dirv):
    for r in np.linspace(0.04,0.7,40):
        q=Point(p[0]+dirv[0]*r,p[1]+dirv[1]*r)
        for i,c in enumerate(comps):
            if c.covers(q) and c.area>0.3: return i
        if coreU.covers(q): return 'core'
    return None
for d in doors:
    pt=np.array(d['at'])
    best=None;bd=9
    for w in walls:
        ls=LineString(w['path']); dd=ls.distance(Point(pt))
        if dd<bd: bd=dd;best=w
    if best is None or bd>0.15:
        bad+=1;print('  DOOR NO WALL',d);continue
    seg=np.array(best['path'][-1])-np.array(best['path'][0]);seg=seg/np.linalg.norm(seg)
    n=np.array([-seg[1],seg[0]])
    a=first_comp(pt,n); b=first_comp(pt,-n)
    if a is None or b is None or a==b:
        bad+=1;print('  DOOR BAD',d,a,b);continue
    adj.setdefault(a,set()).add(b); adj.setdefault(b,set()).add(a)
print('bad doors',bad)
# open-plan (zero thickness) walls are passable openings
for w in walls:
    if w['thickness']==0:
        p0=np.array(w['path'][0]);p1=np.array(w['path'][-1]);mid=(p0+p1)/2
        seg=p1-p0;seg=seg/np.linalg.norm(seg);n=np.array([-seg[1],seg[0]])
        a=first_comp(mid,n);b=first_comp(mid,-n)
        if a is not None and b is not None and a!=b:
            adj.setdefault(a,set()).add(b);adj.setdefault(b,set()).add(a)
# connectivity per unit: all unit comps reachable from entrance
for u in sorted(targets):
    uc=[i for i,uu_ in comp_unit.items() if uu_==u]
    pubc=[i for i in range(len(comps)) if comp_unit.get(i) is None]+['core']
    # BFS from pub through doors
    seen=set(pubc); stack=list(pubc)
    while stack:
        x=stack.pop()
        for y in adj.get(x,[]):
            if y not in seen: seen.add(y); stack.append(y)
    miss=[i for i in uc if i not in seen]
    if miss: print('  unit',u,'UNREACHABLE comps',len(miss),[round(comps[i].area,1) for i in miss])
# facade contact for living/bedroom/kitchen
innerb=inner.boundary
for lab,ci in labcomps:
    if ci is None or lab.get('unit') is None: continue
    if lab['type'] in ('living','bedroom','kitchen'):
        c=comps[ci]
        touch=c.distance(outline.boundary)
        if touch>FAC+0.08 and lab['type']!='kitchen':
            print('  NO FACADE',lab['type'],'unit',lab['unit'],'area %.1f'%c.area)
print('done')
