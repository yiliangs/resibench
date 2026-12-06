import sys,math
exec(open(sys.argv[1]).read())
cw=[]
for w in walls:
    for p in clipwall(w['path']): cw.append({'path':p,'thickness':w['thickness']})
rs,parts=rooms(cw,labels)
def roomat(pt):
    P=Point(pt)
    for i,r in enumerate(rs):
        if r is not None and r.buffer(1e-6).contains(P): return i
    for c in CORES:
        if c.buffer(0.01).contains(P): return 'core'
    return None
def name(i): return 'core' if i=='core' else (None if i is None else '%s%s@%s'%(labels[i]['type'],labels[i].get('unit',''),labels[i]['at']))
import nx_lite as nx
G=nx.Graph(); G.add_nodes_from(range(len(labels)))
bad=0
for dd in doors:
    p=Point(dd['at']); best=None
    for w in cw:
        ls=LineString(w['path'])
        if ls.distance(p)<0.02 and w['thickness']>0:
            # segment direction
            cs=w['path']
            for a,b in zip(cs,cs[1:]):
                seg=LineString([a,b])
                if seg.distance(p)<0.02: best=(a,b,w['thickness'])
    if not best: print('door not on wall',dd); bad+=1; continue
    a,b,t=best; dx,dy=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dy); ux,uy=dx/L,dy/L; nx_,ny_=-uy,ux
    x,y=dd['at']; o=t/2+0.05; hw=dd['width']/2
    sides=[]
    for sgn in (1,-1):
        ids=set(roomat((x+sgn*o*nx_+k*hw*ux, y+sgn*o*ny_+k*hw*uy)) for k in (-1,0,1))
        sides.append(ids)
    if any(len(s)!=1 for s in sides) or None in sides[0]|sides[1]: print('door bad sides',dd,[ [name(i) for i in s] for s in sides]); bad+=1; continue
    A,B=sides[0].pop(),sides[1].pop()
    if A=='core' or B=='core': print('door to core',dd,name(A),name(B)); continue
    G.add_edge(A,B)
    ua,ub=labels[A].get('unit'),labels[B].get('unit')
    if dd['kind']=='entrance' and not ((ua is None) ^ (ub is None)): print('entrance wrong',dd,name(A),name(B))
    if dd['kind']=='room' and ua!=ub: print('room door between units',dd,name(A),name(B))
for w in cw:
    if w['thickness']==0:
        ls=LineString(w['path'])
        for f in [0.1,0.3,0.5,0.7,0.9]:
            q=ls.interpolate(f,normalized=True); cs=w['path']; dx,dy=cs[-1][0]-cs[0][0],cs[-1][1]-cs[0][1]; L=math.hypot(dx,dy)
            A=roomat((q.x-dy/L*0.05,q.y+dx/L*0.05)); B=roomat((q.x+dy/L*0.05,q.y-dx/L*0.05))
            if isinstance(A,int) and isinstance(B,int) and A!=B: G.add_edge(A,B)
for u in range(6):
    ids=[i for i,l in enumerate(labels) if l.get('unit')==u]
    pub=[i for i,l in enumerate(labels) if 'unit' not in l]
    comp=nx.node_connected_component(G,ids[0])
    miss=[name(i) for i in ids if i not in comp]
    print('unit',u,'connected' if not miss else miss, 'reaches public', any(p in comp for p in pub))
# demising: rooms of different units / public touching without wall
for i,r in enumerate(rs):
    for j,s in enumerate(rs):
        if j<=i or r is None or s is None: continue
        if r.distance(s)<0.05:
            ui,uj=labels[i].get('unit','P'),labels[j].get('unit','P')
            if ui!=uj: print('touch',name(i),name(j),r.distance(s))
    for c in CORES:
        if r is not None and r.distance(c)<0.05 and 'unit' in labels[i]: print('unit touches core',name(i))
cov=unary_union([r for r in rs if r]+CORES+[wallpoly(w['path'],w['thickness']) for w in cw if w['thickness']>0]+[O.difference(INNER)])
print('coverage',cov.intersection(O).area/O.area)
print('unlabelled parts',[round(p.area,2) for p in parts if not any(p.equals(r) for r in rs if r) and p.area>0.3])
