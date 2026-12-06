import json, sys, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, split
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from geo import *

def build(spec, local=True, out='layout.json', png='plan.png'):
    T = toglobal if local else (lambda p: (round(p[0],2),round(p[1],2)))
    f = spec['facade']
    walls=[{"path":[list(T(p)) for p in w['path']],"thickness":w['t']} for w in spec['walls']]
    labels=[]
    for l in spec['labels']:
        d={"at":list(T(l['at'])),"type":l['type']}
        if 'unit' in l: d['unit']=l['unit']
        labels.append(d)
    doors=[{"at":list(T(d['at'])),"width":d['w'],"kind":d.get('kind','room')} for d in spec['doors']]
    res={"facade":f,"walls":walls,"labels":labels,"doors":doors}
    json.dump(res,open(out,'w'))
    loc={"facade":f,"walls":[{"path":w['path'],"thickness":w['t']} for w in spec['walls']],"labels":spec['labels'],
         "doors":[{"at":d['at'],"width":d['w'],"kind":d.get('kind','room')} for d in spec['doors']]}
    analyse(loc, png, 'local')
    print('=== global check')
    analyse(res, 'plan_g.png')
    return res

def analyse(res, png, frame='global'):
    if frame=='local':
        Ol=[tolocal(p) for p in O]; STe=[tolocal(p) for p in ST['exterior']]; STh=[[tolocal(p) for p in ST['holes'][0]]]; ELl=[tolocal(p) for p in EL]
    else:
        Ol=O; STe=ST['exterior']; STh=ST['holes']; ELl=EL
    outline=Polygon(Ol)
    f=res['facade']
    inner=outline.buffer(-f, join_style=2)
    st=Polygon(STe,STh); el=Polygon(ELl)
    cores=unary_union([st,el])
    wallgeo=[]
    for w in res['walls']:
        t=w['thickness']
        ls=LineString(w['path'])
        wallgeo.append(ls.buffer(max(t,0.002)/2, cap_style=2, join_style=2))
    W=unary_union(wallgeo)
    free=inner.difference(W).difference(cores)
    pieces=list(free.geoms) if hasattr(free,'geoms') else [free]
    # core overlap check
    ov=W.intersection(cores).area
    print('wall/core overlap', round(ov,3))
    areas={}
    used=[]
    fig,ax=plt.subplots(figsize=(12,14))
    ax.fill(*outline.exterior.xy,color='#ddd')
    ax.fill(*inner.exterior.xy,color='white')
    for g in (W.geoms if hasattr(W,'geoms') else [W]):
        ax.fill(*g.exterior.xy,color='k')
    ax.fill(*st.exterior.xy,color='#999'); ax.fill(*el.exterior.xy,color='#666')
    cols={'living':'#fc9','kitchen':'#f99','bedroom':'#9cf','bathroom':'#9ff','corridor':'#ff9','storeroom':'#ccc','balcony':'#9f9','dining':'#fcf'}
    tot={}
    for l in res['labels']:
        p=Point(l['at'])
        hit=[pc for pc in pieces if pc.contains(p)]
        if not hit: print('LABEL MISS',l); continue
        pc=hit[0]
        if any(pc.equals(u) for u in used): print('DOUBLE LABEL', l)
        used.append(pc)
        ax.fill(*pc.exterior.xy,color=cols[l['type']],alpha=.8)
        u=l.get('unit','P')
        ax.text(*l['at'],f"{l['type'][:4]}{u}\n{pc.area:.1f}",ha='center',fontsize=8)
        print(u,l['type'],round(pc.area,2), 'minw', round(2*pc.buffer(-0.0).minimum_rotated_rectangle.length,1))
        if l['type']!='balcony': tot[u]=tot.get(u,0)+pc.area
        else: tot[str(u)+'bal']=tot.get(str(u)+'bal',0)+pc.area
    for pc in pieces:
        if not any(pc.equals(u) for u in used) and pc.area>0.05: print('UNLABELLED',round(pc.area,2),pc.representative_point())
    print({k:round(v,1) for k,v in tot.items()})
    unl=sum(pc.area for pc in pieces if not any(pc.equals(u) for u in used))
    print('coverage',round(1-unl/outline.area,3))
    for d in res['doors']:
        c='r' if d['kind']=='entrance' else 'b'
        ax.plot(*d['at'],'o',color=c)
    ax.set_aspect('equal'); fig.savefig(png,dpi=70)
