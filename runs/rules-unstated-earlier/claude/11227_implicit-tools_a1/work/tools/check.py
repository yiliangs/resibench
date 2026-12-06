import sys; sys.path.insert(0,'/home/agent/work/tools')
from frame import *
def check(lay,glob=False):
    R=build(lay,glob); comps=R['comps']
    lab={}
    for lb,ci in R['rooms']:
        if ci is None: print('MISS',lb); continue
        lab[ci]=lb
    def key(ci): 
        lb=lab.get(ci); 
        return None if lb is None else lb.get('unit','pub')
    # doors
    edges=[]
    for d in lay['doors']:
        p=Point(d['at'])
        best=None
        for w in lay['walls']:
            ls=LineString(w['path']); dd=ls.distance(p)
            if dd<=max(w['thickness'],0.01)/2+1e-6 and (best is None or w['thickness']>best[0]['thickness']): best=(w,ls)
        if best is None: print('DOOR NOT IN WALL',d); continue
        w,ls=best
        s=ls.project(p); q=ls.interpolate(s); q2=ls.interpolate(min(s+0.01,ls.length)); q1=ls.interpolate(max(s-0.01,0))
        tx,ty=q2.x-q1.x,q2.y-q1.y; n=math.hypot(tx,ty); tx/=n; ty/=n; nx,ny=-ty,tx
        off=w['thickness']/2+0.06
        sides=[]
        for sgn in (1,-1):
            cs=set()
            for a in (-d['width']/2+0.02,0,d['width']/2-0.02):
                pt=Point(q.x+sgn*nx*off+a*tx,q.y+sgn*ny*off+a*ty)
                hit=[i for i,c in enumerate(comps) if c.contains(pt)]
                cs.add(hit[0] if hit else -1)
            sides.append(cs)
        ok=all(len(s)==1 and -1 not in s for s in sides) and sides[0]!=sides[1]
        a=list(sides[0])[0]; b=list(sides[1])[0]
        ka,kb=key(a),key(b)
        if not ok: print('BAD DOOR',d,sides,[lab.get(x,{}).get('type') for s in sides for x in s])
        else:
            if d['kind']=='entrance' and not ((ka=='pub')!=(kb=='pub')): print('ENTRANCE not unit-public',d,ka,kb)
            if d['kind']=='room' and ka!=kb: print('ROOM door across units',d,ka,kb)
            edges.append((a,b))
    # connectivity per unit
    import collections
    adj=collections.defaultdict(set)
    for a,b in edges: adj[a].add(b); adj[b].add(a)
    # zero-thickness adjacency within unit
    for i in lab:
        for j in lab:
            if i<j and key(i)==key(j) and comps[i].distance(comps[j])<0.02: adj[i].add(j); adj[j].add(i)
    pubs=[i for i in lab if key(i)=='pub']
    seen=set(pubs); st=list(pubs)
    while st:
        x=st.pop()
        for y in adj[x]:
            if y not in seen: seen.add(y); st.append(y)
    for i in lab:
        if i not in seen: print('UNREACHABLE',lab[i])
    # demising
    for i in lab:
        for j in lab:
            if i<j and key(i)!=key(j):
                dd=comps[i].distance(comps[j])
                if dd<0.24: print('THIN demising',lab[i],lab[j],round(dd,3))
    for i in lab:
        for t,c in R['cores']:
            dd=comps[i].distance(c)
            if key(i)!='pub' and dd<0.2: print('UNIT touches core',lab[i],t,round(dd,3))
    pubcores=[t for t,c in R['cores'] if any(comps[i].distance(c)<0.02 for i in pubs)]
    print('cores touching public:',pubcores)
    # facade contact for habitable
    outl=R['outline'].exterior
    for i,lb in lab.items():
        if lb['type'] in ('living','bedroom','kitchen'):
            # length of room boundary within f+0.02 of outline
            b=comps[i].exterior
            near=b.intersection(R['outline'].exterior.buffer(lay['facade']+0.02))
            L=near.length/1.0
            if L<1.2: print('NO/LOW FACADE',lb['type'],lb.get('unit'),lb['at'],round(L,2))
    # room metrics
    for i,lb in lab.items():
        c=comps[i]; mrr=c.minimum_rotated_rectangle
        xs=mrr.exterior.coords; e=[math.dist(xs[k],xs[k+1]) for k in range(2)]
        # inscribed width estimate: max r such that buffer(-r) non-empty
        lo,hi=0,3
        for _ in range(20):
            m=(lo+hi)/2
            if c.buffer(-m).is_empty: hi=m
            else: lo=m
        if lb['type'] in('bedroom','living') and 2*lo<2.6: print('NARROW',lb,round(2*lo,2))
        if lb['type']=='corridor' and 2*lo<1.15: print('NARROW corr',lb,round(2*lo,2))
    return R
if __name__=='__main__':
    ns={}
    exec(open('/home/agent/work/tools/lay.py').read(),ns)
    lay={'facade':ns['F'],'walls':ns['walls'],'labels':ns['labels'],'doors':ns['doors']}
    check(lay)
