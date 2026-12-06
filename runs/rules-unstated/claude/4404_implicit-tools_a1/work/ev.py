import json,math,sys
from shapely.geometry import Polygon,LineString,Point,MultiPolygon
from shapely.ops import unary_union,polygonize
exec(open('geo.py').read())
def build(L,rotated=True):
    F=L['facade']
    outl=OUT
    inner=outl.buffer(-F,join_style=2)
    ws=[]
    for w in L['walls']:
        t=w['thickness']; p=w['path']
        if t>0:
            ws.append(LineString(p).buffer(t/2,cap_style=2,join_style=2))
    W=unary_union(ws)
    C=unary_union([c for _,c in CORES])
    free=inner.difference(W).difference(C)
    zl=[LineString(w['path']) for w in L['walls'] if w['thickness']==0]
    geoms=list(free.geoms) if hasattr(free,'geoms') else [free]
    if zl:
        lines=unary_union([g.boundary for g in geoms]+zl)
        geoms=[p for p in polygonize(lines) if free.contains(p.representative_point())]
    rooms=[]
    for lab in L['labels']:
        pt=Point(lab['at'])
        hit=[g for g in geoms if g.contains(pt)]
        rooms.append((lab,hit[0] if hit else None))
    return inner,W,C,geoms,rooms
if __name__=='__main__':
    L=json.load(open(sys.argv[1]))
    inner,W,C,geoms,rooms=build(L)
    from collections import defaultdict
    U=defaultdict(float)
    used=set()
    for lab,g in rooms:
        if g is None: print('MISS',lab); continue
        if id(g) in used: print('DUP',lab)
        used.add(id(g))
        U[lab.get('unit','pub')]+=g.area
        print(lab.get('unit','pub'),lab['type'],round(g.area,2),'bbox',[round(v,2) for v in g.bounds])
    for g in geoms:
        if id(g) not in used and g.area>0.05: print('UNLABELED',round(g.area,2),[round(v,2) for v in g.bounds])
    prog={p['unit_index']:p['net_area'] for p in D['programme']}
    for k in sorted(U,key=str): print(k,round(U[k],1),prog.get(k),'%+.1f%%'%((U[k]/prog[k]-1)*100) if k in prog else '')
    cov=(sum(g.area for lab,g in rooms if g is not None)+W.intersection(OUT).area+C.area+(OUT.area-inner.area))/OUT.area
    print('coverage approx',round(cov,3))
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    fig,ax=plt.subplots(figsize=(9,24))
    cols=['#f4a','#4af','#fa4','#4fa','#a4f','#af4','#48f','#ccc']
    x,y=OUT.exterior.xy; ax.plot(x,y,'k')
    for lab,g in rooms:
        if g is None: continue
        u=lab.get('unit',7)
        for gg in (g.geoms if hasattr(g,'geoms') else [g]):
            x,y=gg.exterior.xy; ax.fill(x,y,color=cols[u],alpha=0.5)
        ax.text(*lab['at'],f"{u}{lab['type'][:3]}\n{g.area:.1f}",fontsize=6,ha='center')
    for gg in (W.geoms if hasattr(W,'geoms') else [W]):
        x,y=gg.exterior.xy; ax.fill(x,y,color='k')
    for gg in (C.geoms if hasattr(C,'geoms') else [C]):
        x,y=gg.exterior.xy; ax.fill(x,y,color='r')
    for d in L['doors']:
        ax.plot(*d['at'],'go' if d['kind']=='room' else 'bs',ms=4)
    ax.set_aspect('equal'); ax.grid(True,lw=0.2)
    ax.set_xticks(range(0,19)); ax.set_yticks(range(0,49))
    plt.savefig('plan.png',dpi=70,bbox_inches='tight')
