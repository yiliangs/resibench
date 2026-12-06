import sys
exec(open(sys.argv[1]).read())
from collections import defaultdict
cw=[]
for w in walls:
    for p in clipwall(w['path']): cw.append({'path':p,'thickness':w['thickness']})
rs,parts=rooms(cw,labels)
tot=defaultdict(float)
for L,r in zip(labels,rs):
    a=r.area if r else 0
    fac=r.exterior.buffer(0.02).intersection(INNER.exterior).length if r else 0
    print(L.get('unit','-'),L['type'],L['at'],round(a,2),'facade%.1f'%fac)
    if 'unit' in L and L['type']!='balcony': tot[L['unit']]+=a
tg={p['unit_index']:p['net_area'] for p in d['programme']}
for u in sorted(tot): print('unit',u,round(tot[u],1),'target',tg[u],'%+.1f%%'%(100*(tot[u]/tg[u]-1)))
used=[r for r in rs if r]
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig,ax=plt.subplots(figsize=(8,22))
def pl(g,**k):
    gs=[g] if g.geom_type=='Polygon' else list(g.geoms)
    for q in gs:
        x,y=q.exterior.xy; ax.fill(x,y,**k)
pl(O,fc='#ddd',ec='k')
pl(INNER,fc='w',ec='none')
for c in CORES: pl(c,fc='#888')
for w in cw:
    if w['thickness']>0: pl(wallpoly(w['path'],w['thickness']),fc='k')
    else: ax.plot(*LineString(w['path']).xy,'r:')
for p in parts:
    if not any(p.equals(r) for r in used): pl(p,fc='#f88',alpha=.5)
for L,r in zip(labels,rs):
    ax.text(L['at'][0],L['at'][1],'%s%s\n%.1f'%(L['type'][:4],L.get('unit',''),r.area if r else 0),fontsize=7,ha='center')
for dd in doors:
    ax.plot(*dd['at'],'o',color='lime' if dd['kind']=='room' else 'blue',ms=4)
ax.set_aspect('equal'); ax.set_ylim(sys.argv[2:] and float(sys.argv[2]) or -3, sys.argv[3:] and float(sys.argv[3]) or 60)
plt.savefig('plot.png',dpi=110,bbox_inches='tight')
