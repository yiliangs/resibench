import json
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import polygonize, unary_union
from collections import defaultdict
inp=json.load(open('/home/agent/work/input.json'))
L=json.load(open('/home/agent/work/layout.json'))
outline=Polygon(inp['outline'])
cores=[Polygon(c['polygon']) for c in inp['cores']]
FAC=L['facade']
band=outline.difference(outline.buffer(-FAC))
walls=[(LineString(w['path']),w['thickness']) for w in L['walls']]
# walls inside outline?
bad=[i for i,(ls,th) in enumerate(walls) if not outline.buffer(0.03).contains(ls)]
print('walls outside outline:',bad)
lines=[ls for ls,th in walls]+[outline.buffer(-FAC).exterior]+[c.exterior for c in cores]
faces=list(polygonize(unary_union(lines)))
labels=L['labels']
def lab_at(f):
    for lab in labels:
        if f.contains(Point(lab['at'])): return lab
    return None
areas=defaultdict(float); cnt=defaultdict(lambda:defaultdict(int)); finfo=[]
for f in faces:
    lab=lab_at(f)
    if lab is None: continue
    net=f.difference(band)
    for ls,th in walls:
        if th>0: net=net.difference(ls.buffer(th/2,cap_style=2))
    for c in cores: net=net.difference(c)
    u=lab.get('unit')
    finfo.append((lab,net.area,f))
    if u is not None:
        areas[u]+=net.area; cnt[u][lab['type']]+=1
tg={0:100,1:101,2:111,3:111,4:76,5:77}
for u in sorted(tg): print('unit',u,'%.1f'%areas[u],'tgt',tg[u],'%+.1f'%(areas[u]-tg[u]),dict(cnt[u]))
# door on wall check
dw=[]
for dr in L['doors']:
    p=Point(dr['at']); ok=any(ls.distance(p)<0.06 for ls,th in walls if th>0)
    if not ok: dw.append(dr)
print('doors not on wall:',dw)
# connectivity
wallU=unary_union([ls for ls,th in walls if th>0])
adj=defaultdict(list)
fl=[f for lab,a,f in finfo]
for i in range(len(fl)):
    for j in range(i+1,len(fl)):
        sh=fl[i].boundary.intersection(fl[j].boundary)
        segs=[sh] if sh.geom_type=='LineString' else (list(sh.geoms) if sh.geom_type=='MultiLineString' else [])
        for s in segs:
            if s.length>0.4 and wallU.buffer(0.08).contains(s):
                adj[i].append((j,s)); adj[j].append((i,s)); break
def edge(p):
    for i in range(len(fl)):
        for j,s in adj[i]:
            if s.distance(p)<0.08: return (min(i,j),max(i,j))
    return None
g=defaultdict(set)
for dr in L['doors']:
    e=edge(Point(dr['at']))
    if e: g[e[0]].add(e[1]); g[e[1]].add(e[0])
pub=[i for i,(lab,a,f) in enumerate(finfo) if lab['type']=='corridor' and 'unit' not in lab]
seen=set(pub); st=list(pub)
while st:
    x=st.pop()
    for y in g[x]:
        if y not in seen: seen.add(y); st.append(y)
unreach=[finfo[i][0] for i in range(len(fl)) if i not in seen]
print('unreachable:',unreach)
print('faces',len(faces),'labelled',len(finfo))
