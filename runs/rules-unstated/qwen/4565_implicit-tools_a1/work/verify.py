import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
d=json.load(open('/home/agent/work/layout.json'))
OUT=[[3.63,8.4],[3.57,8.42],[3.57,8.43],[2.14,8.81],[0.15,9.33],[0.13,9.22],[0.0,9.26],[0.42,10.87],[0.31,10.9],[1.72,16.29],[1.9,16.24],[2.01,16.66],[2.36,18.01],[2.18,18.06],[2.32,18.6],[3.44,22.86],[3.67,22.8],[3.68,22.82],[4.75,22.54],[9.85,21.2],[11.42,20.79],[20.51,18.41],[20.63,18.38],[20.82,18.33],[21.72,18.09],[21.95,18.03],[22.82,17.8],[31.01,15.65],[34.96,14.62],[38.74,13.63],[38.74,13.61],[38.97,13.55],[37.91,9.47],[37.71,8.74],[37.54,8.79],[37.07,7.01],[37.25,6.96],[36.79,5.21],[35.84,1.57],[35.71,1.6],[35.29,0.0],[35.16,0.03],[35.19,0.14],[34.23,0.4],[31.8,1.03],[31.79,0.99],[31.72,1.01],[31.73,1.05],[21.3,3.78],[21.3,3.77],[21.23,3.78],[21.24,3.8],[18.08,4.63],[17.72,4.72],[17.72,4.71],[17.65,4.73],[17.66,4.74],[16.27,5.1],[14.15,5.66],[14.14,5.65],[14.11,5.65],[14.08,5.66],[14.08,5.68],[3.64,8.42]]
CORES=[[[16.42,14.78],[15.54,11.41],[14.13,11.78],[14.48,13.11],[14.28,13.17],[9.04,14.54],[9.57,16.57],[13.05,15.66]],[[24.59,10.45],[24.25,9.12],[22.84,9.49],[23.72,12.86],[30.56,11.06],[30.03,9.03],[24.73,10.42],[24.73,10.41]]]
PROG={0:(3.5,63),1:(3.5,63),2:(3.5,70),3:(2.5,52),4:(3.5,70),5:(2.5,53)}
outline=Polygon(OUT); cores=unary_union([Polygon(c) for c in CORES])
F=d['facade']
assert F<=0.45
fb=outline.difference(outline.buffer(-F))
wp=[]; zl=[]
for w in d['walls']:
    assert w['thickness']<=0.45, w
    ls=LineString(w['path'])
    if w['thickness']<=0: zl.append(ls)
    else: wp.append(ls.buffer(w['thickness']/2,cap_style=2,join_style=2))
wu=unary_union(wp) if wp else Polygon()
eps=unary_union([l.buffer(0.004,cap_style=2) for l in zl]) if zl else Polygon()
blocked=unary_union([fb,wu,cores,eps])
free=outline.difference(blocked)
faces=[g for g in (free.geoms if hasattr(free,'geoms') else [free]) if g.area>0.05]
def face_at(xy):
    p=Point(xy)
    for f in faces:
        if f.contains(p): return f
    return None
net={u:0.0 for u in PROG}; rooms={u:[] for u in PROG}; problems=[]
seen={}
for lab in d['labels']:
    f=face_at(lab['at'])
    if f is None: problems.append(('label in wall/none',lab)); continue
    u=lab.get('unit'); t=lab['type']
    if id(f) in seen: problems.append(('dup face',lab,seen[id(f)]))
    seen[id(f)]=lab
    if u is not None:
        net[u]+=f.area; rooms[u].append(t)
print('=== net / rooms ===')
for u,(rm,ta) in PROG.items():
    bc=rooms[u].count('bedroom'); lv=rooms[u].count('living'); kt=rooms[u].count('kitchen')
    expect_bc=int(rm-1)  # 3.5->2 bed, 2.5->1 bed (living=1, kitchen=0.5)
    ok = (lv>=1 and kt>=1 and bc==expect_bc)
    print(f'u{u}: net {net[u]:.1f}/{ta} ({100*(net[u]-ta)/ta:+.1f}%) rooms={sorted(rooms[u])} comp_ok={ok}')
    if not ok: problems.append(('room mix',u,rooms[u]))
cor=sum(f.area for f in faces if any(lab.get('unit') is None and lab['type']=='corridor' and face_at(lab['at']) is f for lab in d['labels']))
# coverage
labf=set()
for lab in d['labels']:
    f=face_at(lab['at'])
    if f is not None: labf.add(id(f))
unused=[f for f in faces if id(f) not in labf]
cov=100*(outline.area-sum(f.area for f in unused))/outline.area
print('coverage %.2f%%'%cov, 'unused', [round(f.area,2) for f in unused])
if cov<95: problems.append(('coverage',cov))
# doors on walls
for dr in d['doors']:
    p=Point(dr['at']); ok=False
    for w in d['walls']:
        ls=LineString(w['path'])
        if ls.distance(p)<=w['thickness']/2+0.06: ok=True; break
    if not ok: problems.append(('door not on wall',dr))
# entrance connectivity: each unit has an entrance door whose two sides are unit & (corridor or core)
print('doors',len(d['doors']),'entrances',sum(1 for x in d['doors'] if x['kind']=='entrance'))
print('PROBLEMS:' if problems else 'NO PROBLEMS')
for p in problems: print('  ',p)
