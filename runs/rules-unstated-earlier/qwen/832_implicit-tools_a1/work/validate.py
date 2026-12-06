import json
import numpy as np
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, split

data=json.load(open('/home/agent/work/input.json'))
L=json.load(open('/home/agent/work/layout.json'))
plate=Polygon(data['outline'])
FAC=L['facade']
inner=plate.buffer(-FAC,join_style=2)
facade_band=plate.difference(inner)
cores=[Polygon(c['polygon']) for c in data['cores']]
bands=[]; zero=[]; lines=[]
for w in L['walls']:
    ls=LineString(w['path']); lines.append(ls)
    if w['thickness']>0:
        bands.append(ls.buffer(w['thickness']/2,cap_style=2 if not ls.is_ring else 1))
    else:
        zero.append(ls)
obs=unary_union([facade_band,unary_union(bands),unary_union(cores)])
free=plate.difference(obs)
comps=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
# split by zero-thickness lines
final=[]
for c in comps:
    parts=[c]
    for z in zero:
        np_=[]
        for p in parts:
            if p.intersects(z):
                r=split(p,z)
                np_.extend(list(r.geoms))
            else: np_.append(p)
        parts=np_
    final.extend(parts)
final=[f for f in final if f.area>0.05]
def comp_of(pt):
    p=Point(pt)
    for c in final:
        if c.contains(p): return c
    return None
problems=[]
seen={}
for lab in L['labels']:
    c=comp_of(lab['at'])
    if c is None: problems.append(('label not in space',lab)); continue
    k=id(c); seen.setdefault(k,[]).append(lab)
for k,labs in seen.items():
    if len(labs)>1: problems.append(('multi-label space',[(l['type'],l.get('unit')) for l in labs]))
print('final spaces:',len(final),' labels:',len(L['labels']),' labeled spaces:',len(seen))
unlab=[c for c in final if id(c) not in seen]
print('unlabeled spaces:',[round(c.area,2) for c in unlab])
# doors on walls
for d in L['doors']:
    p=Point(d['at'])
    if not any(ls.distance(p)<0.06 for ls in lines): problems.append(('door off wall',d))
# unit nets
tgt={p['unit_index']:p['net_area'] for p in data['programme']}
ua={}
for lab in L['labels']:
    if 'unit' in lab:
        c=comp_of(lab['at']); ua.setdefault(lab['unit'],set()).add(id(c))
cb={id(c):c for c in final}
print('=== unit nets ===')
for ui in sorted(ua):
    a=sum(cb[k].area for k in ua[ui])
    print(f'U{ui} tgt {tgt[ui]} net {a:.2f} dev {100*(a-tgt[ui])/tgt[ui]:+.1f}% rooms {len(ua[ui])}')
print('=== PROBLEMS ===',len(problems))
for p in problems: print(p)

# render
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MP
fig,ax=plt.subplots(figsize=(14,12))
ax.add_patch(MP(np.array(plate.exterior.coords),closed=True,fill=False,ec='k',lw=2))
for c in cores: ax.add_patch(MP(np.array(c.exterior.coords),closed=True,fc='0.6',ec='k'))
for w in L['walls']:
    p=np.array(w['path'])
    ax.plot(p[:,0],p[:,1],'-',lw=max(0.5,w['thickness']*8),color='0.2')
cols={'living':'#ffd','#bedroom':'#dff','#kitchen':'#fdf','#bathroom':'#dfd','corridor':'#eee','storeroom':'#fde'}
for lab in L['labels']:
    c=comp_of(lab['at'])
    if c is not None:
        col=cols.get(lab['type'],'#fff') if 'unit' in lab else '#ccc'
        ax.add_patch(MP(np.array(c.exterior.coords),closed=True,fc=col,ec='none',alpha=0.6))
    ax.plot(*lab['at'],'r.',ms=3)
for d in L['doors']:
    ax.plot(*d['at'],'b+',ms=6)
ax.set_aspect('equal'); ax.autoscale_view()
plt.savefig('/home/agent/work/layout.png',dpi=110,bbox_inches='tight')
print('rendered layout.png')
