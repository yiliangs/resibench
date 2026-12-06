import json, math, sys
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
from shapely import affinity
from inp import D
A=24.603030003560377
def corepoly(c):
    p=c['polygon']
    if isinstance(p,dict): return Polygon(p['exterior'],p.get('holes',[]))
    return Polygon(p)
def evaluate(L, verbose=True, png=None):
    O=Polygon(D['outline']); f=L['facade']
    inner=O.buffer(-f,join_style=2)
    walls=[]
    for w in L['walls']:
        t=w['thickness']; ls=LineString(w['path'])
        walls.append(ls.buffer(max(t,0.002)/2,cap_style=2,join_style=2))
    W=unary_union(walls)
    cores=unary_union([corepoly(c) for c in D['cores']])
    sp=inner.difference(W).difference(cores)
    polys=list(sp.geoms) if hasattr(sp,'geoms') else [sp]
    polys=[p for p in polys if p.area>0.01]
    lab={}
    res=[]
    for i,l in enumerate(L['labels']):
        pt=Point(l['at']); hit=[j for j,p in enumerate(polys) if p.contains(pt)]
        if not hit: print('LABEL MISS',l); continue
        j=hit[0]
        if j in lab: print('DOUBLE LABEL',l,L['labels'][lab[j]])
        lab[j]=i
    units={}
    for j,i in lab.items():
        l=L['labels'][i]; a=polys[j].area
        if l['type']!='balcony' and 'unit' in l: units[l['unit']]=units.get(l['unit'],0)+a
        res.append((l.get('unit','-'),l['type'],round(a,2)))
    if verbose:
        for r in sorted(res,key=lambda r:(str(r[0]),r[1])): print(r)
        print('units',{k:round(v,1) for k,v in sorted(units.items())})
        tgt={p['unit_index']:p['net_area'] for p in D['programme']}
        print('dev',{k:round(100*(units.get(k,0)-tgt[k])/tgt[k],1) for k in tgt})
        un=sum(p.area for j,p in enumerate(polys) if j not in lab)
        print('unlabeled area',round(un,2), 'coverage', round(1-un/O.area,4))
        for j,p in enumerate(polys):
            if j not in lab and p.area>0.05: print('  unl',round(p.area,2),[round(c,2) for c in p.representative_point().coords[0]])
        # core contacts
        for j,i in lab.items():
            l=L['labels'][i]
            if 'unit' in l and polys[j].distance(cores)<0.02: print('CORE TOUCH',l)
        # wall-core overlap
        print('wall/core overlap',round(W.intersection(cores).area,3))
        # doors
        for d in L['doors']:
            pt=Point(d['at'])
            ws=[k for k,w in enumerate(walls) if w.buffer(1e-6).contains(pt)]
            if not ws and not inner.buffer(0.001).exterior.distance(pt)<f: print('DOOR NOT IN WALL',d)
            # find sides
            sides=set()
            for k in ws[:1]:
                wl=L['walls'][k]; ls=LineString(wl['path']); s=ls.project(pt)
                p1=ls.interpolate(max(s-0.01,0)); p2=ls.interpolate(min(s+0.01,ls.length))
                dx,dy=p2.x-p1.x,p2.y-p1.y; n=math.hypot(dx,dy); nx,ny=-dy/n,dx/n
                for sg in (1,-1):
                    q=Point(pt.x+sg*nx*(wl['thickness']/2+0.05),pt.y+sg*ny*(wl['thickness']/2+0.05))
                    h=[j for j,p in enumerate(polys) if p.contains(q)]
                    if h and h[0] in lab:
                        l=L['labels'][lab[h[0]]]; sides.add((l.get('unit','P'),l['type']))
                    else: sides.add(('?',))
            print('door',d['kind'],d['width'],sorted(sides,key=str))
    if png:
        import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
        fig,ax=plt.subplots(figsize=(22,22))
        rot=lambda g: affinity.rotate(g,-A,origin=(0,0))
        def fill(g,**k):
            g=rot(g)
            for p in (g.geoms if hasattr(g,'geoms') else [g]):
                if p.geom_type=='Polygon':
                    ax.fill(*p.exterior.xy,**k)
        fill(O.difference(inner),color='k')
        fill(W,color='0.3')
        fill(cores,color='orange')
        cols={'living':'#f9e79f','bedroom':'#aed6f1','kitchen':'#f5b7b1','bathroom':'#a3e4d7','corridor':'#e5e8e8','storeroom':'#d7bde2','balcony':'#abebc6','dining':'#fad7a0'}
        for j,i in lab.items():
            l=L['labels'][i]; fill(polys[j],color=cols[l['type']],alpha=.8)
            c=rot(polys[j]).representative_point()
            ax.text(c.x,c.y,f"{l.get('unit','P')}\n{l['type'][:4]}\n{polys[j].area:.1f}",ha='center',va='center',fontsize=8)
        for d in L['doors']:
            p=rot(Point(d['at'])); ax.plot(p.x,p.y,'r^' if d['kind']=='entrance' else 'bo',ms=7)
        ax.set_aspect('equal'); plt.savefig(png,dpi=60,bbox_inches='tight')
    return units
if __name__=='__main__':
    L=json.load(open(sys.argv[1])); evaluate(L,png=sys.argv[2] if len(sys.argv)>2 else None)
