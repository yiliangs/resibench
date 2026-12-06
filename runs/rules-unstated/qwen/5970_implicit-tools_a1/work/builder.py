import json, numpy as np
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, polygonize
INP=json.load(open('/home/agent/work/input.json')); outline=Polygon(INP['outline'])
d=np.array([-0.1403,1.0]); d/=np.linalg.norm(d); u=np.array([d[1],-d[0]])
def xy(s,t): p=s*d+t*u; return (round(float(p[0]),2),round(float(p[1]),2))
def st(p): p=np.array(p); return (float(p@d),float(p@u))
FAC=0.30
inner=outline.buffer(-FAC,join_style=2)
cores=[Polygon(c['polygon']) for c in INP['cores']]
coreU=unary_union(cores)

# ---- room rectangles: (s0,s1,t0,t1,type,unit,rid) ----
R=[]
def room(s0,s1,t0,t1,typ,unit,rid): R.append((s0,s1,t0,t1,typ,unit,rid))
OPEN=set()
def opent(a,b): OPEN.add(frozenset((a,b)))

def make_unit(un, ae, af, L1, B1, nbed, tongue=None, dining=False):
    dirn = 1.0 if af>ae else -1.0
    L = abs(af-ae)
    def sx(x0,x1):
        a=ae+dirn*x0; b=ae+dirn*x1
        return (min(a,b),max(a,b))
    SP=1.2
    room(*sx(0,2.4),5,L1,'kitchen',un,'kitchen')
    room(*sx(2.4,L),5,L1,'living',un,'living')
    room(*sx(0,2.4),L1,B1,'corridor',un,'corr')
    room(*sx(2.4,L),B1-SP,B1,'corridor',un,'corr')
    room(*sx(2.4,5.0),L1,B1-SP,'bathroom',un,'bath')
    room(*sx(5.0,6.6),L1,B1-SP,'storeroom',un,'store')
    if dining and L-6.6>1.5:
        room(*sx(6.6,L),L1,B1-SP,'dining',un,'dining')
        opent(('living',un),('dining',un))
    else:
        room(*sx(6.6,L),L1,B1-SP,'living',un,'living')
    if nbed==2:
        room(*sx(0,3.6),B1,27,'bedroom',un,'bed1')
        room(*sx(3.6,L),B1,27,'bedroom',un,'bed2')
    else:
        room(*sx(0,L/3),B1,27,'bedroom',un,'bed1')
        room(*sx(L/3,2*L/3),B1,27,'bedroom',un,'bed2')
        room(*sx(2*L/3,L),B1,27,'bedroom',un,'bed3')
    if tongue:
        ts0,ts1,tt0,tt1=tongue
        room(ts0,ts1,tt0,tt1,'kitchen',un,'kitchen')
    opent(('living',un),('kitchen',un))
    opent(('kitchen',un),('corr',un))

make_unit(0, 7.37, -2.42, 16.2, 19.95, 3, (7.37,8.82,5,16.2), True)
make_unit(1, 12.35, 19.52, 16.2, 18.84, 2, (8.82,12.35,5,16.2), False)
make_unit(4, 27.06, 19.52, 15.1, 18.84, 2, (27.06,28.45,5,15.1), False)
make_unit(3, 29.84, 37.47, 15.1, 17.66, 2, (28.45,29.84,5,15.1), False)
make_unit(5, 46.76, 37.47, 13.9, 17.66, 2, None, True)
make_unit(2, 49.52, 59.34, 13.9, 16.52, 3, (46.76,49.52,5,13.9), True)

# ---- public landings + bump pocket ----
PUB=[]  # (s0,s1,t0,t1)
PUB.append((7.37,12.35,16.2,18.6))   # south landing
PUB.append((27.06,29.84,15.1,17.5)) # mid landing
PUB.append((46.76,49.52,13.9,16.31))# north landing
PUB.append((10.19,12.26,22.19,26.01))# south bump pocket
PUB.append((8.46,10.19,23.32,25.39))# south bump pocket around lift

def rectpoly(s0,s1,t0,t1): return Polygon([xy(s0,t0),xy(s1,t0),xy(s1,t1),xy(s0,t1)])

# build territories
rooms=[]
for s0,s1,t0,t1,typ,un,rid in R:
    g=rectpoly(s0,s1,t0,t1).intersection(inner).difference(coreU)
    if g.is_empty or g.area<0.05:
        print('EMPTY/SMALL room',typ,un,rid,(s0,s1,t0,t1),round(g.area,3)); continue
    rooms.append((g,typ,un,rid,(s0,s1,t0,t1)))
pubs=[]
for p in PUB:
    g=rectpoly(*p).intersection(inner).difference(coreU)
    if g.is_empty or g.area<0.05:
        print('EMPTY/SMALL pub',p,round(g.area,3)); continue
    pubs.append((g,p))

spaces=[]  # (poly, key, unit, kind, bb, typ)
for poly,typ,un,rid,bb in rooms: spaces.append((poly,(rid,un),un,'room',bb,typ))
for i,(poly,p) in enumerate(pubs): spaces.append((poly,('pub',i),None,'pub',p,'corridor'))

walls=[]  # (path_st, thickness)
def addwall(p1,p2,th): walls.append((p1,p2,th))

# grid edges: for each pair of spaces, shared boundary segment
def shared_edge(b1,b2):
    s0=max(b1[0],b2[0]); s1=min(b1[1],b2[1])
    t0=max(b1[2],b2[2]); t1=min(b1[3],b2[3])
    # vertical edge (constant s) if s-ranges touch
    edges=[]
    if abs(b1[1]-b2[0])<1e-6 or abs(b2[1]-b1[0])<1e-6:
        sc=b1[1] if abs(b1[1]-b2[0])<1e-6 else b2[1]
        if t1-t0>1e-6: edges.append(((sc,t0),(sc,t1)))
    if abs(b1[3]-b2[2])<1e-6 or abs(b2[3]-b1[2])<1e-6:
        tc=b1[3] if abs(b1[3]-b2[2])<1e-6 else b2[3]
        if s1-s0>1e-6: edges.append(((s0,tc),(s1,tc)))
    return edges

CIRC={'corridor','living','dining','kitchen'}
doors=[]
for i in range(len(spaces)):
    for j in range(i+1,len(spaces)):
        pi,ki,ui,kindi,bbi,ti=spaces[i]; pj,kj,uj,kindj,bbj,tj=spaces[j]
        edges=shared_edge(bbi,bbj)
        if not edges: continue
        if ki==kj: continue  # same room id+unit: merge, no wall
        sameunit = (ui==uj and ui is not None)
        bothpub = (kindi=='pub' and kindj=='pub')
        if bothpub: continue
        if kindi!=kindj or (not sameunit and not bothpub):
            th=0.45  # demising / public boundary
        else:
            pair=frozenset((ki,kj))
            th=0.0 if pair in OPEN else 0.22
        for e in edges: addwall(e[0],e[1],th)
        if th==0.0: continue
        if kindi!=kindj:
            if (kindi=='room')!=(kindj=='room'):
                roomtyp = ti if kindi=='room' else tj
                if roomtyp=='corridor':
                    for e in edges:
                        mid=((e[0][0]+e[1][0])/2,(e[0][1]+e[1][1])/2)
                        doors.append((mid,1.0,'entrance',ki,kj))
        elif sameunit:
            if ti in CIRC or tj in CIRC:
                if not (ti in {'bedroom','bathroom','storeroom'} and tj in {'bedroom','bathroom','storeroom'}):
                    for e in edges:
                        mid=((e[0][0]+e[1][0])/2,(e[0][1]+e[1][1])/2)
                        doors.append((mid,0.85,'room',ki,kj))

# core enclosure walls
for ci,c in enumerate(cores):
    ring=list(c.exterior.coords)
    for a,b in zip(ring[:-1],ring[1:]):
        walls.append((st(a),st(b),0.25))
for mid,w in [((9.86,18.60),1.0),((9.47,23.32),0.95),((11.2,22.19),0.9),
              ((28.45,17.50),1.0),((29.1,22.19),0.95),
              ((48.14,16.31),1.0),((48.8,21.06),0.95)]:
    doors.append((mid,w,'room',('core',0),('core',1)))

# ---- clip walls to outline (no overshoot) ----
def clip_wall(p1,p2,th):
    ln=LineString([xy(*p1),xy(*p2)])
    inter=ln.intersection(outline)
    parts=[]
    if inter.is_empty: return parts
    geoms=inter.geoms if hasattr(inter,'geoms') else [inter]
    for g in geoms:
        if g.geom_type=='LineString' and g.length>0.02:
            parts.append(([(round(x,2),round(y,2)) for x,y in g.coords],th))
        elif g.geom_type=='MultiLineString':
            for gg in g.geoms:
                if gg.length>0.02: parts.append(([(round(x,2),round(y,2)) for x,y in gg.coords],th))
    return parts
walls_xy=[]
for p1,p2,th in walls: walls_xy.extend(clip_wall(p1,p2,th))

# ---- regions ----
wallpolys=[LineString(path).buffer(max(th/2,0.001),cap_style=2,join_style=2) for path,th in walls_xy]
WU=unary_union(wallpolys)
facade_band=outline.difference(inner)
free=inner.difference(WU).difference(coreU)
regions=[g for g in (free.geoms if hasattr(free,'geoms') else [free]) if g.area>0.05]
from shapely.prepared import prep
preps=[prep(g) for g in regions]
def reg_at(s,t):
    pt=Point(xy(s,t))
    for i,pp in enumerate(preps):
        if pp.contains(pt): return i
    return None

# label points: merge room polys by key
from collections import defaultdict
keypoly=defaultdict(list); keytyp={}
for poly,typ,un,rid,bb in rooms:
    keypoly[(rid,un)].append(poly); keytyp[(rid,un)]=typ
labels=[]  # (st, typ, un, key)
for k,ps in keypoly.items():
    g=unary_union(ps); c=g.representative_point()
    labels.append((st((c.x,c.y)),keytyp[k],k[1],k))
pubkeys=[]
for i,(poly,p) in enumerate(pubs):
    c=poly.representative_point(); k=('pub',i)
    labels.append((st((c.x,c.y)),'corridor',None,k)); pubkeys.append(k)

# map region -> key/typ/un
reginfo={}
for idx,g in enumerate(regions):
    found=None
    for (lst,typ,un,k) in labels:
        if g.contains(Point(xy(*lst))): found=(typ,un,k); break
    reginfo[idx]=found
unit_area={k:0.0 for k in [0,1,2,3,4,5]}
unassigned=[]
for idx,g in enumerate(regions):
    f=reginfo[idx]
    if f is None: unassigned.append(g.area); continue
    typ,un,k=f
    if un is not None: unit_area[un]+=g.area

# ---- door region sides + pruning ----
def door_sides(mid):
    s,t=mid; res=set()
    for ds,dt in [(0.30,0),(-0.30,0),(0,0.30),(0,-0.30)]:
        r=reg_at(s+ds,t+dt)
        if r is not None: res.add(r)
    return res
door_recs=[]
for (mid,w,kind,ki,kj) in doors:
    sides=door_sides(mid)
    door_recs.append({'mid':mid,'w':w,'kind':kind,'sides':sides})
# prune: non-circ rooms keep one door
NONCIRC={'bedroom','bathroom','storeroom'}
keep=[True]*len(door_recs)
seen=defaultdict(int)
for i,dr in enumerate(door_recs):
    if dr['kind']=='entrance': continue
    for r in dr['sides']:
        f=reginfo.get(r)
        if f and f[0] in NONCIRC:
            seen[r]+=1
            if seen[r]>1: keep[i]=False
doors2=[dr for i,dr in enumerate(door_recs) if keep[i]]

# ---- connectivity (doors + zero walls) ----
# zero-wall connections: regions separated by th==0 wall are adjacent
adj=defaultdict(set)
for dr in doors2:
    sl=list(dr['sides'])
    for a in sl:
        for b in sl:
            if a!=b: adj[a].add(b); adj[b].add(a)
# open plan: connect regions whose keys are in OPEN
keyreg={}
for idx,f in reginfo.items():
    if f: keyreg[f[2]]=idx
for pair in OPEN:
    a,b=tuple(pair)
    if a in keyreg and b in keyreg:
        ra,rb=keyreg[a],keyreg[b]; adj[ra].add(rb); adj[rb].add(ra)
# entrance region per unit = region on unit side of entrance door
ent={}
for dr in doors2:
    if dr['kind']!='entrance': continue
    for r in dr['sides']:
        f=reginfo.get(r)
        if f and f[1] is not None: ent[f[1]]=r
print('--- connectivity ---')
for un in [0,1,2,3,4,5]:
    if un not in ent: print(f'u{un}: NO ENTRANCE'); continue
    reach=set(); stack=[ent[un]]
    while stack:
        x=stack.pop()
        if x in reach: continue
        reach.add(x)
        stack.extend(adj[x]-reach)
    missing=[]
    for idx,f in reginfo.items():
        if f and f[1]==un and idx not in reach: missing.append(f[2])
    print(f'u{un}: reached {sum(1 for i in reach if reginfo.get(i) and reginfo[i][1]==un)} rooms, missing={missing}')

nets={0:100,1:87,2:107,3:81,4:81,5:93}
print('--- net areas ---')
for k in [0,1,4,3,5,2]:
    print(f'u{k}: net={unit_area[k]:7.2f} target={nets[k]} diff={unit_area[k]-nets[k]:6.2f}')
print('unassigned', round(sum(unassigned),2),'count',len(unassigned))
used=unary_union([g for g in regions]+[coreU,facade_band,WU])
print('coverage', round(used.intersection(outline).area/outline.area*100,2),'%')

# ---- emit layout.json ----
out={'facade':FAC,'walls':[],'labels':[],'doors':[]}
for path,th in walls_xy:
    out['walls'].append({'path':[list(p) for p in path],'thickness':round(th,2)})
for idx,g in enumerate(regions):
    f=reginfo[idx]
    if f is None: continue
    typ,un,k=f
    c=g.representative_point()
    lab={'at':[round(c.x,2),round(c.y,2)],'type':typ}
    if un is not None: lab['unit']=un
    out['labels'].append(lab)
for dr in doors2:
    out['doors'].append({'at':list(xy(*dr['mid'])),'width':dr['w'],'kind':dr['kind']})
json.dump(out,open('/home/agent/work/layout.json','w'),indent=1)
json.dump({'walls':walls,'labels':labels,'doors':[{**d,'sides':list(d['sides'])} for d in doors2],'reginfo':{str(k):v for k,v in reginfo.items()}},open('/home/agent/work/_dbg.json','w'))
print('wrote layout.json: walls',len(out['walls']),'labels',len(out['labels']),'doors',len(out['doors']))
