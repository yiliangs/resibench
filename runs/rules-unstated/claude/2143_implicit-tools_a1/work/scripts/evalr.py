import sys, json
sys.path.insert(0,'/home/agent/work/scripts')
from geom import *
from shapely.geometry import box
from shapely import affinity
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
J=json.load(open('/home/agent/work/layout.json'))
O=Polygon(D['outline']); f=J['facade']
inner=O.buffer(-f,join_style=2)
band=O.difference(inner)
cores=[corepoly(k) for k in D['cores']]
wp=[];zl=[]
for wl in J['walls']:
    ls=LineString(wl['path'])
    if wl['thickness']>0: wp.append(ls.buffer(wl['thickness']/2,cap_style=2,join_style=2))
    else: zl.append(ls.buffer(0.0005,cap_style=2))
WALLS=unary_union(wp)
free=inner.difference(WALLS).difference(unary_union(cores))
free2=free.difference(unary_union(zl)) if zl else free
polys=[g for g in getattr(free2,'geoms',[free2]) if g.area>1e-4]
# core overlap
for k,cp in zip(D['cores'],cores):
    ov=cp.intersection(WALLS).area
    if ov>0.005: print('WALL OVERLAPS CORE',k['type'],round(ov,3))
spaces={}
for i,l in enumerate(J['labels']):
    pt=Point(l['at']); hit=[j for j,g in enumerate(polys) if g.contains(pt)]
    if not hit: print('LABEL IN NOTHING',l); continue
    j=hit[0]
    if j in spaces: print('DUP LABEL',l, spaces[j])
    spaces[j]=l
units={}
for j,l in spaces.items():
    if l['type']=='balcony': continue
    u=l.get('unit','pub'); units.setdefault(u,0); units[u]+=polys[j].area
for u in sorted(units,key=str): print('unit',u,round(units[u],1))
unl=[(round(g.area,2),[round(x,1) for x in g.centroid.coords[0]]) for j,g in enumerate(polys) if j not in spaces]
print('unlabelled',sorted(unl,reverse=True)[:12], 'sum',round(sum(a for a,_ in unl),2))
cov=(sum(polys[j].area for j in spaces)+unary_union(cores).area+WALLS.intersection(O).area+band.area)/O.area
print('coverage',round(cov,4))
for j,l in sorted(spaces.items(),key=lambda x:(str(x[1].get('unit')),x[1]['type'])):
    g=polys[j]; mr=g.minimum_rotated_rectangle
    print(l.get('unit'),l['type'],round(g.area,2))
# doors: find spaces on either side
def which(pt):
    for j,g in enumerate(polys):
        if g.distance(pt)<0.02: yield j
for d in J['doors']:
    pt=Point(d['at'])
    near=[j for j,g in enumerate(polys) if g.distance(pt)<0.3]
    nm=[(spaces[j]['type'],spaces[j].get('unit')) if j in spaces else 'UNL' for j in near]
    cn=[k['type'] for k,cp in zip(D['cores'],cores) if cp.distance(pt)<0.3]
    print('door',d['kind'],nm,cn)
# render local
fig,ax=plt.subplots(figsize=(12,26))
ax.fill(*L(O).exterior.xy,fc='#444') if False else None
def L(g):
    return affinity.rotate(g,-math.degrees(a),origin=(0,0))
def _L(g): return affinity.rotate(g,-math.degrees(a),origin=(0,0))
def draw(g,**kw):
    g=L(g)
    for p in getattr(g,'geoms',[g]):
        x,y=p.exterior.xy; ax.fill(x,y,**kw)
cols={'living':'#f6d55c','dining':'#f9e79f','kitchen':'#f5b041','bedroom':'#85c1e9','bathroom':'#76d7c4','corridor':'#d7dbdd','storeroom':'#bb8fce','balcony':'#abebc6'}
draw(O,fc='#444')
for j,g in enumerate(polys):
    l=spaces.get(j); c=cols[l['type']] if l else 'red'
    if l and 'unit' not in l: c='#aaaaaa'
    draw(g,fc=c,ec='k',lw=0.3)
    if l:
        p=L(g).representative_point(); ax.text(p.x,p.y,f"{l['type'][:4]}{l.get('unit','')}\n{g.area:.1f}",fontsize=7,ha='center')
for g in wp: draw(g,fc='k')
for z in zl:
    draw(z.buffer(0.02),fc='w')
for cp,k in zip(cores,D['cores']): draw(cp,fc='#e74c3c' if k['type']=='staircase' else '#922b21')
for d in J['doors']:
    p=L(Point(d['at'])); ax.plot(p.x,p.y,'o',ms=d['width']*8,mfc='none',mec='g' if d['kind']=='room' else 'm',mew=2)
ax.set_aspect('equal'); plt.savefig('/home/agent/work/plan.png',dpi=60,bbox_inches='tight')
