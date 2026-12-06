import sys, json; sys.path.insert(0,'/home/agent/work/scripts')
exec(open('/home/agent/work/scripts/layout.py').read())
cells,walls,doors,labels,left=build(P)
def U2(p): x,y=unrot(p); return [round(x,2),round(y,2)]
out={'facade':FAC,'walls':[],'labels':[],'doors':[]}
from shapely.geometry import Polygon as _P
stairs=[_P(c['polygon']) for c in D['cores'] if c['type']=='staircase']
for c in D['cores']:
    g=_P(c['polygon']).buffer(0.1,join_style=2,mitre_limit=5)
    pts=[[round(x,2),round(y,2)] for x,y in g.exterior.coords]
    if c['type']=='elevator':
        pts=pts[:-1]; n=len(pts)
        from shapely.geometry import LineString as _L
        dist=[min(s.distance(_L([pts[i],pts[(i+1)%n]])) for s in stairs) for i in range(n)]
        i=min(range(n),key=lambda k:dist[k])
        print('elevator open edge dist',round(dist[i],3))
        pts=[pts[(i+1+k)%n] for k in range(n)]  # starts at end of shared edge, ends at its start
    out['walls'].append({'path':pts,'thickness':0.22})
for p,t in walls[len(CB):]:
    pts=[U2(q) for q in p]
    # dedupe consecutive
    q2=[pts[0]]+[q for a,q in zip(pts,pts[1:]) if q!=a]
    if len(q2)<2: continue
    out['walls'].append({'path':q2,'thickness':round(t,2)})
for (pt,t,un,n) in labels:
    d={'at':U2(pt),'type':t}
    if un is not None: d['unit']=un
    out['labels'].append(d)
for (p,w,kind,a,b) in doors:
    out['doors'].append({'at':U2(p),'width':w,'kind':kind})
json.dump(out,open('/home/agent/work/layout.json','w'))
print(len(out['walls']),len(out['labels']),len(out['doors']))
