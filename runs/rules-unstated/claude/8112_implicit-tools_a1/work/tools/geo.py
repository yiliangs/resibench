import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
O=[[1.73, 10.64], [1.87, 10.82], [3.65, 13.21], [5.32, 12.21], [9.42, 17.69], [9.98, 18.45], [8.53, 19.79], [10.43, 22.32], [10.58, 22.52], [12.14, 24.6], [12.48, 25.07], [12.9, 24.82], [14.1, 24.1], [14.74, 24.95], [18.83, 30.42], [18.82, 30.42], [17.34, 31.69], [19.13, 34.08], [19.2, 34.18], [20.97, 36.54], [22.62, 35.55], [22.86, 35.87], [31.7, 29.26], [31.71, 29.27], [31.97, 29.08], [29.5, 25.78], [29.25, 25.97], [29.24, 25.97], [29.14, 26.05], [28.79, 26.32], [26.25, 22.92], [24.79, 20.97], [20.83, 15.68], [20.43, 15.13], [16.01, 9.21], [15.02, 7.89], [14.58, 7.3], [12.01, 3.87], [12.73, 3.34], [12.59, 3.16], [12.6, 3.14], [10.45, 0.26], [10.44, 0.26], [10.25, 0.0], [3.64, 4.95], [1.48, 6.56], [1.47, 6.55], [1.22, 6.73], [1.42, 7.0], [0.96, 7.43], [0.0, 8.32]]
CORES=[[[11.09, 11.76], [15.21, 8.68], [13.87, 6.89], [9.75, 9.97]],[[25.08, 21.89], [20.93, 24.99], [22.3, 26.82], [26.45, 23.71]]]
def G(p): u,v=p; return (round(0.6*u+0.8*v,2), round(0.8*u-0.6*v,2))
def L(p): x,y=p; return (0.6*x+0.8*y, 0.8*x-0.6*y)
def evaluate(lay, plot=None):
    f=lay['facade']
    out=Polygon(O)
    inner=out.buffer(-f, join_style=2)
    cores=[Polygon(c) for c in CORES]
    wl=[]
    for w in lay['walls']:
        t=w['thickness']
        ls=LineString(w['path'])
        if t>0: wl.append(ls.buffer(t/2, cap_style=2, join_style=2))
        else: wl.append(ls.buffer(0.005, cap_style=2, join_style=2))
    W=unary_union(wl)
    free=inner.difference(W).difference(unary_union(cores))
    faces=list(free.geoms) if isinstance(free,MultiPolygon) else [free]
    res=[]; used=set()
    for lb in lay['labels']:
        p=Point(lb['at']); hit=None
        for i,fc in enumerate(faces):
            if fc.contains(p): hit=i
        if hit is None: print('LABEL IN NO FACE',lb); continue
        if hit in used: print('DUP LABEL', lb)
        used.add(hit)
        res.append((lb, faces[hit]))
    unused=[fc for i,fc in enumerate(faces) if i not in used and fc.area>0.01]
    for fc in unused: print('UNUSED face area %.2f at'%fc.area, [round(c,2) for c in L(fc.representative_point().coords[0])])
    units={}
    for lb,fc in res:
        k=lb.get('unit','pub')
        units.setdefault(k,[]).append((lb['type'],round(fc.area,2)))
    for k in sorted(units,key=str):
        tot=sum(a for _,a in units[k]); print(k, round(tot,1), units[k])
    cov=(out.area-sum(fc.area for fc in unused))/out.area
    print('coverage',round(cov,4))
    if plot:
        import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
        fig,ax=plt.subplots(figsize=(22,10))
        def lp(poly): return [L(c) for c in poly.exterior.coords]
        def draw(poly,**kw):
            xs,ys=zip(*lp(poly)); ax.fill(xs,ys,**kw)
        draw(out,color='#444')
        draw(inner,color='white')
        for c in cores: draw(c,color='#999')
        cols={'living':'#fd9','kitchen':'#f96','dining':'#fc9','bedroom':'#9cf','bathroom':'#9fc','corridor':'#ddd','storeroom':'#c9c','balcony':'#cfc'}
        for lb,fc in res:
            draw(fc,color=cols[lb['type']] if 'unit' in lb else '#bbb')
            c=L(fc.representative_point().coords[0])
            ax.text(c[0],c[1],'%s\n%s %.1f'%(lb['type'][:4],lb.get('unit','P'),fc.area),ha='center',va='center',fontsize=7)
        for d in lay['doors']:
            c=L(d['at']); ax.plot(c[0],c[1],'r^' if d['kind']=='entrance' else 'bo',ms=5)
        ax.set_aspect('equal'); ax.grid(True,alpha=.3)
        ax.set_xticks(range(6,44)); 
        plt.tight_layout(); plt.savefig(plot,dpi=70)
    return res
