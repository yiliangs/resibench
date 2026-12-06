import json,sys,math
sys.path.insert(0,'/home/agent/work')
from data import d
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union, nearest_points
L=json.load(open('/home/agent/work/layout.json'))
O=Polygon(d['outline']); F=L['facade']
inner=O.buffer(-F,join_style=2)
cores=[Polygon(c['polygon']) for c in d['cores']]
wb=[]
for w in L['walls']:
    if w['thickness']>0: wb.append(LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2))
W=unary_union(wb)
free=inner.difference(W).difference(unary_union(cores))
faces=list(getattr(free,'geoms',[free]))
lab_of={}
for i,l in enumerate(L['labels']):
    p=Point(l['at']); hit=[j for j,f in enumerate(faces) if f.contains(p)]
    if not hit: print('LABEL NOT IN FACE',i,l); continue
    lab_of.setdefault(hit[0],[]).append(i)
for j,ls in lab_of.items():
    if len(ls)>1: print('MULTI LABEL FACE',[L['labels'][i] for i in ls], round(faces[j].area,2))
for j,f in enumerate(faces):
    if j not in lab_of and f.area>0.005: print('unlabeled face',round(f.area,3),[round(v,2) for v in f.centroid.coords[0]])
prog={0:92,1:76,2:101,3:54,4:37,5:65,6:65}
ua={}
for j,ls in lab_of.items():
    l=L['labels'][ls[0]]; u=l.get('unit')
    ua[u]=ua.get(u,0)+faces[j].area
    f=faces[j]; mrr=f.minimum_rotated_rectangle
    xs=sorted(LineString(mrr.exterior.coords[:3]).length for _ in [0])
    ed=[Point(mrr.exterior.coords[k]).distance(Point(mrr.exterior.coords[k+1])) for k in range(2)]
    print(f"  u={u} {l['type']:9s} {f.area:6.2f}  {min(ed):.2f}x{max(ed):.2f}")
for u in sorted(k for k in ua if k is not None): print('unit',u,round(ua[u],1),'target',prog[u],f"{100*(ua[u]/prog[u]-1):+.1f}%")
print('public',round(ua.get(None,0),1))
# doors
def face_at(p):
    for j,f in enumerate(faces):
        if f.contains(p): return j
    return None
import collections
G=collections.defaultdict(set)
for k,dd in enumerate(L['doors']):
    p=Point(dd['at'])
    # find wall containing
    best=None
    for w in L['walls']:
        ls=LineString(w['path']); dist=ls.distance(p)
        if dist<=w['thickness']/2+1e-3 and (best is None or dist<best[0]): best=(dist,ls,w['thickness'])
    if best is None: print('DOOR not on wall',k,dd); continue
    _,ls,t=best
    pr=ls.project(p); a=ls.interpolate(max(pr-0.01,0)); b=ls.interpolate(min(pr+0.01,ls.length))
    dx,dy=b.x-a.x,b.y-a.y; n=math.hypot(dx,dy); dx,dy=dx/n,dy/n
    res=[]
    for off in (-dd['width']/2+0.02,0,dd['width']/2-0.02):
        q=Point(p.x+dx*off,p.y+dy*off)
        A=face_at(Point(q.x-dy*(t/2+0.06),q.y+dx*(t/2+0.06))); Bf=face_at(Point(q.x+dy*(t/2+0.06),q.y-dx*(t/2+0.06)))
        res.append((A,Bf))
    if len(set(res))!=1 or None in res[0]: print('DOOR BAD',k,dd,res); continue
    A,Bf=res[0]
    G[A].add(Bf); G[Bf].add(A)
    la=[L['labels'][i] for i in lab_of.get(A,[])]; lb=[L['labels'][i] for i in lab_of.get(Bf,[])]
    ua_=la[0].get('unit') if la else 'X'; ub_=lb[0].get('unit') if lb else 'X'
    if dd['kind']=='entrance' and not ((ua_ is None) ^ (ub_ is None)): print('ENTRANCE wrong',k,la,lb)
    if dd['kind']=='room' and ua_!=ub_: print('ROOM door across units',k,la,lb)
# reachability from public corridors
pub=[j for j in lab_of if L['labels'][lab_of[j][0]].get('unit') is None]
seen=set(pub); st=list(pub)
while st:
    x=st.pop()
    for y in G[x]:
        if y not in seen: seen.add(y); st.append(y)
for j in lab_of:
    if j not in seen: print('UNREACHABLE',L['labels'][lab_of[j][0]])
# public touches staircase
for j in pub:
    print('public face touches stair:',any(faces[j].distance(c)<0.01 for c in cores[5:7]))
ext=O.exterior
for j,ls in lab_of.items():
    l=L['labels'][ls[0]]
    if l['type'] in ('living','bedroom','kitchen'):
        touch=faces[j].exterior.intersection(O.buffer(-F-0.01,join_style=2).exterior.buffer(0.03)).length/2 if True else 0
        # simpler: length of face boundary within F+0.02 of outline
        b=faces[j].exterior; n=200; cnt=0
        for k in range(n):
            p=b.interpolate(k/n,normalized=True)
            if p.distance(ext)<F+0.03: cnt+=1
        fl=cnt/n*b.length
        if fl<1.5: print('LOW FACADE',l['unit'],l['type'],round(fl,2))
