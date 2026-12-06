import json, math
from geo import *
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, polygonize
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt

OUT=Polygon([L(p) for p in d['outline']])
CORES=[(c['type'],Polygon([L(p) for p in c['polygon']])) for c in d['cores']]
COREU=unary_union([p for _,p in CORES])

def ring(poly,t):
    b=poly.buffer(t/2,join_style=2,mitre_limit=5)
    return [list(map(lambda q:(round(q[0],3),round(q[1],3)),b.exterior.coords))]

def wallgeom(w):
    ls=LineString(w['path'])
    if w['thickness']<=0: return ls.buffer(0.004,cap_style=2)
    return ls.buffer(w['thickness']/2,cap_style=2,join_style=2,mitre_limit=5)

def evaluate(F,walls,labels,doors,prog,png='plan.png',show=True):
    inner=OUT.buffer(-F,join_style=2)
    wu=unary_union([wallgeom(w) for w in walls])
    free=inner.difference(wu).difference(COREU)
    comps=list(free.geoms) if hasattr(free,'geoms') else [free]
    rooms=[]; used=set()
    unit_area={}
    issues=[]
    for lab in labels:
        p=Point(lab['at'])
        hit=[i for i,c in enumerate(comps) if c.contains(p)]
        if not hit: issues.append(('label not in free space',lab)); continue
        i=hit[0]
        if i in used: issues.append(('two labels one space',lab))
        used.add(i)
        rooms.append((lab,comps[i]))
        u=lab.get('unit')
        unit_area[u]=unit_area.get(u,0)+comps[i].area
    unl=[c for i,c in enumerate(comps) if i not in used]
    fig,ax=plt.subplots(figsize=(11,24))
    ax.fill(*OUT.exterior.xy,color='#eee')
    cols=plt.cm.tab10.colors
    for lab,c in rooms:
        u=lab.get('unit')
        col=cols[u%10] if u is not None else (0.8,0.8,0.8)
        for g in (c.geoms if hasattr(c,'geoms') else [c]):
            ax.fill(*g.exterior.xy,color=col,alpha=0.35)
        ax.text(lab['at'][0],lab['at'][1],f"{lab['type'][:4]}{'' if u is None else u}\n{c.area:.1f}",fontsize=7,ha='center',va='center')
    for c in unl:
        if c.area>0.05:
            for g in (c.geoms if hasattr(c,'geoms') else [c]):
                ax.fill(*g.exterior.xy,color='red',alpha=0.8)
    for _,p in CORES: ax.fill(*p.exterior.xy,color='k')
    for g in (wu.geoms if hasattr(wu,'geoms') else [wu]):
        ax.fill(*g.exterior.xy,color='#444',alpha=0.8)
    ax.plot(*OUT.exterior.xy,'k-',lw=1)
    ax.plot(*inner.exterior.xy,'k-',lw=0.5)
    for dd in doors:
        ax.plot(dd['at'][0],dd['at'][1],'o',color='lime' if dd['kind']=='room' else 'magenta',ms=5)
    ax.set_aspect('equal'); ax.set_xticks(range(0,17)); ax.set_yticks(range(-1,38)); ax.grid(True,lw=0.3)
    plt.tight_layout(); plt.savefig(png,dpi=55)
    if show:
        for u in sorted(unit_area,key=lambda x:-1 if x is None else x):
            tgt=next((p['net_area'] for p in prog if p['unit_index']==u),None)
            print('unit',u,'area %.1f'%unit_area[u],'target',tgt)
        for lab,c in rooms: pass
        print('unlabelled >0.3:',[round(c.area,2) for c in unl if c.area>0.3])
        for i in issues: print(i)
        cov=(OUT.area-sum(c.area for c in unl))/OUT.area
        print('coverage',round(cov,4))
    return rooms,unl
