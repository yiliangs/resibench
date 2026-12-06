import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
from data import *
FAC=0.3
P=Polygon([to_local(p) for p in outline])
inner=P.buffer(-FAC,join_style=2)
cpolys=[Polygon([to_local(p) for p in cp]) for t,cp in cores]
def build(walls,labels,doors,show=True,plot=None):
    wb=[]
    for path,t in walls:
        if t>0: wb.append(LineString(path).buffer(t/2,cap_style=2,join_style=2))
        else: wb.append(LineString(path).buffer(0.001,cap_style=2))
    W=unary_union(wb)
    free=inner.difference(W).difference(unary_union(cpolys))
    faces=list(free.geoms) if hasattr(free,'geoms') else [free]
    res={}
    used=set()
    rooms=[]
    for lab in labels:
        pt=Point(lab['at'])
        hit=[i for i,f in enumerate(faces) if f.contains(pt)]
        if not hit: print("LABEL NOT IN FACE",lab); continue
        i=hit[0]
        if i in used: print("DUP FACE",lab)
        used.add(i)
        rooms.append((lab,faces[i]))
    unl=[f for i,f in enumerate(faces) if i not in used and f.area>0.05]
    tot={}
    for lab,f in rooms:
        u=lab.get('unit','pub'); 
        if show: print(u,lab['type'],round(f.area,2), 'bbox',[round(b,2) for b in f.bounds])
        if lab['type']!='balcony': tot[u]=tot.get(u,0)+f.area
    for u in sorted(tot,key=str): print('UNIT',u,round(tot[u],1))
    for f in unl: print('UNLABELLED',round(f.area,2),f.representative_point())
    cov=(P.area-sum(f.area for f in unl))/P.area
    print('coverage',cov)
    # doors check: door point inside a wall
    for d in doors:
        pt=Point(d['at'])
        if not W.buffer(0.01).contains(pt): print("DOOR NOT IN WALL",d)
    if plot:
        import matplotlib; matplotlib.use('Agg')
        import matplotlib.pyplot as plt
        fig,ax=plt.subplots(figsize=(30,8))
        x,y=P.exterior.xy; ax.plot(x,y,'k')
        x,y=inner.exterior.xy; ax.plot(x,y,'k',lw=0.5)
        for c in cpolys: x,y=c.exterior.xy; ax.fill(x,y,color='gray')
        cols={'living':'#fc9','kitchen':'#f96','dining':'#fb8','bedroom':'#9cf','bathroom':'#9fc','corridor':'#eee','storeroom':'#ccc','balcony':'#cfc'}
        for lab,f in rooms:
            gs=f.geoms if hasattr(f,'geoms') else [f]
            for g in gs:
                x,y=g.exterior.xy; ax.fill(x,y,color=cols[lab['type']],alpha=0.8)
            ax.text(lab['at'][0],lab['at'][1],f"{lab['type'][:4]}{lab.get('unit','P')}\n{f.area:.1f}",fontsize=8,ha='center')
        for g in (W.geoms if hasattr(W,'geoms') else [W]):
            from matplotlib.patches import Polygon as MP
            ax.add_patch(MP(list(g.exterior.coords),color='k'))
            for h in g.interiors: ax.add_patch(MP(list(h.coords),color='white'))
        for d in doors:
            ax.plot(*d['at'],'ro' if d['kind']=='entrance' else 'mo',ms=5)
        ax.set_aspect('equal'); ax.set_xticks(range(-1,51)); ax.grid(lw=0.2)
        plt.savefig(plot,dpi=70,bbox_inches='tight')
    return rooms
