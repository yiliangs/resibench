import json,math,sys
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
from geo import d,th,C,S
U0,V0=11.55,-8.64
def L(p):
    x,y=p; u=x*C+y*S; v=-x*S+y*C; return (u-U0,v-V0)
def G(p):
    u,v=p[0]+U0,p[1]+V0; return [round(u*C-v*S,2), round(u*S+v*C,2)]
outl=Polygon([L(p) for p in d['outline']])
cores=[(c['type'],Polygon([L(p) for p in c['polygon']])) for c in d['cores']]
def analyse(lay,local=True,plot=None):
    f=lay['facade']
    inner=outl.buffer(-f,join_style=2)
    T=(lambda p:p) if local else L
    ws=[]
    for w in lay['walls']:
        pts=[T(p) for p in w['path']]
        if w['thickness']>0:
            ws.append(LineString(pts).buffer(w['thickness']/2,cap_style=2,join_style=2))
        else:
            ws.append(LineString(pts).buffer(0.002,cap_style=2,join_style=2))
    W=unary_union(ws)
    free=inner.difference(W).difference(unary_union([c for _,c in cores]))
    parts=list(free.geoms) if hasattr(free,'geoms') else [free]
    res={}
    tot={}
    used=set()
    for lab in lay['labels']:
        p=Point(T(lab['at']))
        hit=[i for i,g in enumerate(parts) if g.contains(p)]
        if not hit: print('LABEL MISS',lab); continue
        i=hit[0]
        if i in used: print('DUP label',lab)
        used.add(i)
        a=parts[i].area
        k=lab.get('unit','pub')
        tot[k]=tot.get(k,0)+a
        print(f"{str(k):4} {lab['type']:10} {a:6.2f}  bbox {[round(z,2) for z in parts[i].bounds]}")
    for i,g in enumerate(parts):
        if i not in used and g.area>0.05: print('UNLABELED',round(g.area,2),[round(z,2) for z in g.bounds])
    print({k:round(v,1) for k,v in tot.items()})
    lab_area=sum(parts[i].area for i in used)
    cov=(outl.area-sum(parts[i].area for i in range(len(parts)) if i not in used))/outl.area
    print('coverage',round(cov,4))
    if plot:
        import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
        fig,ax=plt.subplots(figsize=(10,22))
        def dr(g,**k):
            for gg in (g.geoms if hasattr(g,'geoms') else [g]):
                x,y=gg.exterior.xy; ax.fill(x,y,**k)
        dr(outl,fc='none',ec='k')
        dr(outl.difference(inner),fc='gray')
        dr(W,fc='k')
        for t,c in cores: dr(c,fc='red' if t!='staircase' else 'orange')
        for lab in lay['labels']:
            x,y=T(lab['at']); ax.text(x,y,lab['type'][:4]+str(lab.get('unit','')),ha='center',fontsize=8)
            hit=[g for g in parts if g.contains(Point(x,y))]
            if hit: ax.text(x,y-0.3,f"{hit[0].area:.1f}",ha='center',fontsize=7)
        for dd in lay['doors']:
            x,y=T(dd['at']); ax.plot(x,y,'o',color='blue' if dd['kind']=='room' else 'green')
        ax.set_aspect('equal'); ax.grid(True,lw=0.3)
        ax.set_xticks(range(-1,15)); ax.set_yticks(range(0,29))
        plt.savefig(plot,dpi=60,bbox_inches='tight')
if __name__=='__main__':
    lay=json.load(open(sys.argv[1]))
    analyse(lay,local=True,plot='plan.png')
