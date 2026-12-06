import emu, layout, math
from shapely.geometry import LineString, Point
def seg_dir(path,pt):
    best=None
    for a,b in zip(path[:-1],path[1:]):
        L=LineString([a,b]); dd=L.distance(Point(pt))
        if best is None or dd<best[0]: best=(dd,a,b)
    return best
def run(lay):
    P,inner,W,cores,comps=emu.build(lay)
    labs=lay['labels']
    lab_of={}
    for i,l in enumerate(labs):
        for j,c in enumerate(comps):
            if c.contains(Point(l['at'])): lab_of[j]=l
    stair=[c for t,c in emu.core_polys() if t=='staircase'][0]
    def space_at(p):
        for j,c in enumerate(comps):
            if c.contains(Point(p)): return j
        if stair.contains(Point(p)): return 'STAIR'
        return None
    def name(j):
        if j is None: return 'NONE'
        if j=='STAIR': return 'STAIR'
        l=lab_of.get(j); 
        if l is None: return 'unlab'
        return f"{l['type']}:{l.get('unit','pub')}"
    edges=[]
    for d in lay['doors']:
        p=d['at']; best=None
        for w in lay['walls']:
            b=seg_dir(w['path'],p)
            if b and (best is None or b[0]<best[0]): best=(b[0],b[1],b[2],w['thickness'])
        dd,a,b,t=best
        dx,dy=b[0]-a[0],b[1]-a[1]; n=math.hypot(dx,dy); nx,ny=-dy/n,dx/n
        off=t/2+0.12
        res=[]
        for s in (-1,1):
            # sample several points along door width
            js=set()
            for f in (-0.3,0,0.3):
                q=(p[0]+s*nx*off+f*d['width']*dx/n, p[1]+s*ny*off+f*d['width']*dy/n)
                js.add(space_at(q))
            res.append(js)
        A=res[0];B=res[1]
        ok= len(A)==1 and len(B)==1 and None not in A and None not in B
        ja=list(A)[0] if len(A)==1 else None; jb=list(B)[0] if len(B)==1 else None
        print(('OK ' if ok else 'BAD'), d['kind'], [round(x,2) for x in p], name(ja), '<->', name(jb), round(dd,3), [name(x) for x in A],[name(x) for x in B])
        if ok: edges.append((ja,jb,d['kind']))
    # connectivity per unit from entrance
    import collections
    adj=collections.defaultdict(set)
    for a,b,k in edges: adj[a].add(b); adj[b].add(a)
    # open via zero walls: spaces of same unit touching via zero-thickness wall
    for w in lay['walls']:
        if w['thickness']==0:
            L=LineString(w['path'])
            for i in range(len(comps)):
                for j in range(i+1,len(comps)):
                    if comps[i].distance(L)<0.02 and comps[j].distance(L)<0.02 and comps[i].distance(comps[j])<0.02:
                        if comps[i].intersection(comps[j].buffer(0.02)).length>0 or comps[i].buffer(0.02).intersection(comps[j].buffer(0.02)).area>0.005:
                            adj[i].add(j); adj[j].add(i)
    out={}
    for j,l in lab_of.items():
        u=l.get('unit')
        if u is None: continue
        out.setdefault(u,[]).append(j)
    for u,js in sorted(out.items()):
        ents=[ (a if lab_of.get(a,{}).get('unit')==u else b) for a,b,k in edges if k=='entrance' and (lab_of.get(a,{}).get('unit')==u or lab_of.get(b,{}).get('unit')==u)]
        seen=set(ents); st=list(ents)
        while st:
            x=st.pop()
            for y in adj[x]:
                if y not in seen and lab_of.get(y,{}).get('unit')==u: seen.add(y); st.append(y)
        miss=[name(j) for j in js if j not in seen]
        print('unit',u,'entrances',len(ents),'unreached',miss)
if __name__=='__main__': run(layout.LAY)
