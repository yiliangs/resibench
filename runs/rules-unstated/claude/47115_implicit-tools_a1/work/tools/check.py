import json,sys,math
sys.path.insert(0,'tools')
from sim import simulate
from shapely.geometry import Point,LineString
from shapely.ops import unary_union
inp=json.load(open('input.json')); lay=json.load(open('layout.json'))
res,units,cov,band,W,cores,faces=simulate(lay,inp)
fid={id(fc):i for i,fc in enumerate(faces)}
info={}
for lb,fc in res: info[fid[id(fc)]]=(lb.get('unit'),lb['type'])
segs=[]
for w in lay['walls']:
    p=w['path']
    for a,b in zip(p,p[1:]): segs.append((a,b,w['thickness']))
def faceat(pt):
    for i,fc in enumerate(faces):
        if fc.contains(Point(pt)): return i
    return None
import collections
G=collections.defaultdict(set)
for d in lay['doors']:
    P=Point(d['at'])
    best=min(segs,key=lambda s:LineString([s[0],s[1]]).distance(P))
    a,b,t=best
    if LineString([a,b]).distance(P)>0.03: print('door off wall',d)
    dx,dy=b[0]-a[0],b[1]-a[1];L=math.hypot(dx,dy);nx,ny=-dy/L,dx/L
    off=t/2+0.12
    f1=faceat((P.x+nx*off,P.y+ny*off)); f2=faceat((P.x-nx*off,P.y-ny*off))
    # door extent along wall within segment
    s=((P.x-a[0])*dx+(P.y-a[1])*dy)/L
    if s-d['width']/2<-0.01 or s+d['width']/2>L+0.01: print('door exceeds segment',d,round(s,2),round(L,2))
    if f1 is None or f2 is None: print('door to nothing',d,info.get(f1),info.get(f2)); continue
    G[f1].add(f2);G[f2].add(f1)
    u1,u2=info.get(f1,(None,'?'))[0],info.get(f2,(None,'?'))[0]
    kind='entrance' if (u1 is None)!=(u2 is None) else 'room'
    if kind!=d['kind'] or (u1!=u2 and u1 is not None and u2 is not None): print('door kind mismatch',d,info.get(f1),info.get(f2))
# zero walls adjacency
for w in lay['walls']:
    if w['thickness']>0: continue
    ls=LineString(w['path'])
    for i in info:
        for j in info:
            if i<j and faces[i].buffer(0.02).intersection(faces[j].buffer(0.02)).intersection(ls.buffer(0.03)).area>0.002:
                G[i].add(j);G[j].add(i)
pub=[i for i in info if info[i][0] is None]
seen=set(pub);st=list(pub)
while st:
    x=st.pop()
    for y in G[x]:
        if y not in seen: seen.add(y);st.append(y)
for i in info:
    if i not in seen: print('UNREACHABLE',info[i],round(faces[i].area,2))
print('cov',cov)
