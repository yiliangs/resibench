import json, math, sys
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, polygonize
from rot import fwd, inv, D
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt

o=[fwd(p) for p in D['outline']]
MX=min(p[0] for p in o); MY=min(p[1] for p in o)
def L(p):  # global->local shifted
    q=fwd(p); return (q[0]-MX,q[1]-MY)
def G(p):
    return inv((p[0]+MX,p[1]+MY))

def build(F, walls, labels, doors, out=None, png='plan.png', show=True):
    # convert to global, round
    gw=[{"path":[[round(c,2) for c in G(p)] for p in w[0]],"thickness":w[1]} for w in walls]
    gl=[dict(at=[round(c,2) for c in G(l[0])],type=l[1],**({"unit":l[2]} if l[2] is not None else {})) for l in labels]
    gd=[{"at":[round(c,2) for c in G(d[0])],"width":d[1],"kind":d[2]} for d in doors]
    res={"facade":F,"walls":gw,"labels":gl,"doors":gd}
    if out: open(out,'w').write(json.dumps(res))
    # simulate in global coords
    outl=Polygon(D['outline'])
    inner=outl.buffer(-F,join_style=2)
    fac=outl.difference(inner)
    wl=[]
    for w in gw:
        ls=LineString(w['path'])
        wl.append(ls.buffer(max(w['thickness'],0.002)/2,cap_style=2,join_style=2))
    cores=[]
    for c in D['cores']:
        pg=c['polygon']; cores.append(Polygon(pg) if isinstance(pg,list) else Polygon(pg['exterior'],pg['holes']))
    W=unary_union(wl)
    free=inner.difference(W).difference(unary_union(cores))
    # zero thickness lines split
    zl=[]
    if zl:
        from shapely.ops import split
        geoms=list(free.geoms) if hasattr(free,'geoms') else [free]
        for z in zl:
            ng=[]
            for g in geoms:
                try: ng+=list(split(g,z.buffer(0.0001)).geoms) if False else list(split(g,z).geoms)
                except Exception as e: ng.append(g)
            geoms=ng
    else:
        geoms=list(free.geoms) if hasattr(free,'geoms') else [free]
    areas={}; used=set(); rooms=[]
    for l in gl:
        pt=Point(l['at']); hit=[i for i,g in enumerate(geoms) if g.contains(pt)]
        if not hit: print("LABEL MISS",l, L(l['at'])); continue
        i=hit[0]
        if i in used: print("DUP LABEL",l, L(l['at']))
        used.add(i); rooms.append((geoms[i],l))
        k=l.get('unit','pub'); areas.setdefault(k,0); areas[k]+=geoms[i].area
        if show: print(f"  u{k} {l['type']:10s} {geoms[i].area:6.2f}  {tuple(round(c,1) for c in L(l['at']))}")
    tot_unused=sum(g.area for i,g in enumerate(geoms) if i not in used)
    big=[ (round(g.area,2),tuple(round(c,1) for c in L(g.representative_point().coords[0]))) for i,g in enumerate(geoms) if i not in used and g.area>0.3]
    print("areas",{k:round(v,1) for k,v in areas.items()})
    print("unused",round(tot_unused,2),"big unused",big)
    cov=(outl.area-tot_unused)/outl.area; print("coverage",round(cov,4))
    # cores overlap
    for c in cores:
        ov=c.intersection(W).area+c.intersection(fac).area
        if ov>0.01: print("core overlap",ov)
    # doors
    for d in gd:
        pt=Point(d['at'])
        if not W.buffer(0.01).contains(pt): print("DOOR NOT IN WALL",d,L(d['at']))
    # plot local
    fig,ax=plt.subplots(figsize=(22,8))
    def lp(g,**kw):
        gs=g.geoms if hasattr(g,'geoms') else [g]
        for gg in gs:
            if gg.is_empty: continue
            xs,ys=zip(*[L(p) for p in gg.exterior.coords]); ax.fill(xs,ys,**kw)
    lp(fac,color='k'); lp(W,color='gray')
    for c in cores: lp(c,color='red',alpha=.5)
    cols=['#cfe','#fec','#cef','#fce','#eee']
    for g,l in rooms:
        lp(g,color=cols[l.get('unit',4)],alpha=.8)
        x,y=L(l['at']); ax.text(x,y,f"{l['type'][:4]}{l.get('unit','')}\n{g.area:.1f}",ha='center',va='center',fontsize=7)
    for d in gd:
        x,y=L(d['at']); ax.plot(x,y,'o',color='blue' if d['kind']=='room' else 'magenta',ms=5)
    ax.set_aspect('equal'); ax.set_xticks(range(0,44)); ax.set_yticks(range(0,17)); ax.grid(alpha=.3)
    plt.tight_layout(); plt.savefig(png,dpi=70)
    return res
