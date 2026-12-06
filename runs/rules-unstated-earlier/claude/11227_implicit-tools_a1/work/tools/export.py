import sys; sys.path.insert(0,'/home/agent/work/tools')
from frame import *
from check import check
ns={}
exec(open('/home/agent/work/tools/lay.py').read(),ns)
f=ns['F']
outline=Polygon([toL(p) for p in D['outline']]); inner=outline.buffer(-f,join_style='mitre')
def fix_end(p_prev,p_end):
    pe=Point(p_end)
    if outline.contains(pe) and pe.distance(outline.exterior)>0.03: return p_end
    seg=LineString([p_prev,p_end])
    inter=seg.intersection(outline.exterior)
    pts=[inter] if inter.geom_type=='Point' else [q for q in getattr(inter,'geoms',[]) if q.geom_type=='Point']
    q=min(pts,key=lambda q:pe.distance(q))
    dx,dy=p_end[0]-p_prev[0],p_end[1]-p_prev[1]; n=math.hypot(dx,dy)
    ne=(q.x-dx/n*f/2,q.y-dy/n*f/2)
    if not outline.contains(Point(ne)) or inner.contains(Point(ne)): print('bad end',p_prev,p_end,ne)
    return ne
walls=[]
for w in ns['walls']:
    P=[tuple(p) for p in w['path']]
    P[0]=fix_end(P[1],P[0]); P[-1]=fix_end(P[-2],P[-1])
    walls.append({'path':P,'thickness':w['thickness']})
r=lambda p:[round(p[0],2),round(p[1],2)]
G={'facade':f,
   'walls':[{'path':[r(toG(p)) for p in w['path']],'thickness':w['thickness']} for w in walls],
   'labels':[dict(l,at=r(toG(l['at']))) for l in ns['labels']],
   'doors':[dict(d,at=r(toG(d['at']))) for d in ns['doors']]}
print('--- global check')
R=check(G,glob=True)
tot={}
for lb,ci in R['rooms']:
    u=lb.get('unit','pub'); tot[u]=tot.get(u,0)+R['comps'][ci].area
print({k:round(v,2) for k,v in sorted(tot.items(),key=lambda x:str(x[0]))})
un=[c.area for i,c in enumerate(R['comps']) if i not in {ci for _,ci in R['rooms']}]
print('unlabeled comps',[round(a,3) for a in un])
json.dump(G,open('/home/agent/work/layout.json','w'))
