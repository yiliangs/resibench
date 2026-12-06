import json
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from geom import outline, cores

out=json.load(open('/home/agent/work/layout.json'))
fac=outline.difference(outline.buffer(-out['facade']))
wp=[LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2) for w in out['walls'] if w['thickness']>0]
obst=unary_union([fac]+wp+cores)
free=outline.difference(obst)
polys=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
for w in out['walls']:
    if w['thickness']==0:
        from shapely.ops import split
        line=LineString(w['path']); new=[]
        for p in polys:
            if p.intersects(line): new.extend(list(split(p,line).geoms))
            else: new.append(p)
        polys=new
print("spaces:",len(polys),"labels:",len(out['labels']))
for l in out['labels']:
    pt=Point(l['at'])
    hit=[p for p in polys if p.contains(pt)]
    assert len(hit)==1, (l,len(hit))
    if 'unit' in l:
        for c,name in zip(cores,['elev','stair']):
            d=hit[0].distance(c)
            if d<0.04: print("CORE TOUCH",l['type'],l['unit'],name,round(d,4))
# wall endpoints inside facade band or another wall or core (tolerance-based)
for w in out['walls']:
    if w['path'][0]==w['path'][-1] and len(w['path'])==2:
        print("DEGENERATE zero-length wall:",w)
    for end in (w['path'][0],w['path'][-1]):
        pt=Point(end)
        if not outline.contains(pt) and outline.distance(pt)>0.01:
            print("WALL END outside outline:",end); continue
        ok=fac.distance(pt)<0.011 or any(c.distance(pt)<0.011 for c in cores)
        if not ok:
            for w2 in out['walls']:
                if w2 is w or w2['thickness']==0: continue
                if LineString(w2['path']).distance(pt)<w2['thickness']/2+0.011:
                    ok=True; break
        if not ok: print("WALL END not anchored:",end,w['thickness'])
# doors on wall centerline
for d in out['doors']:
    pt=Point(d['at'])
    dd=min(LineString(w['path']).distance(pt) for w in out['walls'])
    if dd>0.06: print("DOOR off wall:",d['at'],round(dd,3))
# coords <=2 decimals
def chk(v):
    assert abs(v-round(v,2))<1e-9
for w in out['walls']:
    for p in w['path']:
        chk(p[0]); chk(p[1])
for l in out['labels']:
    chk(l['at'][0]); chk(l['at'][1])
for d in out['doors']:
    chk(d['at'][0]); chk(d['at'][1])
print("checks done")
try:
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.patches import Polygon as MP
    fig,ax=plt.subplots(figsize=(14,10))
    ax.add_patch(MP(list(outline.exterior.coords),fill=False,ec='k',lw=2))
    for p in polys:
        ax.add_patch(MP(list(p.exterior.coords),fc='#eeeeee',ec='none'))
    for w in out['walls']:
        if w['thickness']>0:
            g=LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2)
            ax.add_patch(MP(list(g.exterior.coords),fc='k',ec='none'))
        else:
            xs,ys=zip(*w['path']); ax.plot(xs,ys,'k--',lw=0.8)
    for c in cores:
        ax.add_patch(MP(list(c.exterior.coords),fc='#bbbbbb',ec='k'))
    cols={0:'#cfe8cf',1:'#cfe0f5'}
    for l in out['labels']:
        pt=Point(l['at'])
        for p in polys:
            if p.contains(pt):
                if 'unit' in l:
                    ax.add_patch(MP(list(p.exterior.coords),fc=cols[l['unit']],ec='none',alpha=0.6))
                ax.text(l['at'][0],l['at'][1],l['type']+('\nU%d'%l['unit'] if 'unit' in l else ''),ha='center',va='center',fontsize=7)
    for d in out['doors']:
        ax.plot(d['at'][0],d['at'][1],'r+',ms=8)
    ax.set_aspect('equal'); ax.autoscale()
    fig.savefig('/home/agent/work/preview.png',dpi=110,bbox_inches='tight')
    print("preview written")
except ImportError as e:
    print("no matplotlib:",e)
