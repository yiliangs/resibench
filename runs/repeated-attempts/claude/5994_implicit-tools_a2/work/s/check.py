import json,math,sys
from render import build,inp,outline
from shapely.geometry import Point,LineString
L=json.load(open(sys.argv[1] if len(sys.argv)>1 else 'layout.json'))
free,pieces,wallu=build(L)
lab=[None]*len(pieces)
for l in L['labels']:
    for i,p in enumerate(pieces):
        if p.contains(Point(l['at'])): lab[i]=l
def space(pt):
    for i,p in enumerate(pieces):
        if p.buffer(0.001).contains(Point(pt)): return i
    return None
segs=[]
for w in L['walls']:
    for a,b in zip(w['path'],w['path'][1:]): segs.append((LineString([a,b]),w['thickness']))
for a,b in zip(inp['outline'],inp['outline'][1:]+inp['outline'][:1]): segs.append((LineString([a,b]),'F'))
G={}
def name(i): 
    l=lab[i]; return None if l is None else (l.get('unit','P'),l['type'],i)
probs=0
for d in L['doors']:
    p=Point(d['at'])
    cand=[(s.distance(p),s,t) for s,t in segs if t!=0]
    dist,s,t=min(cand,key=lambda x:x[0])
    (x1,y1),(x2,y2)=s.coords; L_=math.hypot(x2-x1,y2-y1); ux,uy=(x2-x1)/L_,(y2-y1)/L_; nx,ny=-uy,ux
    off=(0.3 if t=='F' else t/2)+0.12
    res=[]
    for along in (-d['width']/2+0.02,0,d['width']/2-0.02):
        cx,cy=d['at'][0]+ux*along,d['at'][1]+uy*along
        res.append((space((cx+nx*off,cy+ny*off)),space((cx-nx*off,cy-ny*off))))
    ok=len(set(res))==1 and None not in res[0] and dist<0.05
    a,b=res[1]
    if not ok: print('DOOR PROBLEM',d,res,[name(i) if i is not None else None for i in res[1]],'dist',round(dist,3)); probs+=1
    if a is not None and b is not None:
        G.setdefault(a,set()).add(b); G.setdefault(b,set()).add(a)
        na,nb=name(a),name(b)
        if na and nb:
            if d['kind']=='entrance' and not ({na[0],nb[0]}>={'P'} and na[0]!=nb[0]): print('ENTRANCE not to public',d,na,nb)
            if d['kind']=='room' and na[0]!=nb[0]: print('ROOM DOOR between units',d,na,nb)
# zero-thickness adjacency: pieces of same unit that touch along zero lines
zl=[LineString(w['path']) for w in L['walls'] if w['thickness']==0]
for i in range(len(pieces)):
    for j in range(i+1,len(pieces)):
        inter=pieces[i].intersection(pieces[j])
        if inter.length>0.5:
            G.setdefault(i,set()).add(j); G.setdefault(j,set()).add(i)
            if lab[i] and lab[j] and lab[i].get('unit','P')!=lab[j].get('unit','P'): print('OPEN between units',name(i),name(j))
# reachability from public
pub=[i for i in range(len(pieces)) if lab[i] and 'unit' not in lab[i]]
seen=set(pub); st=list(pub)
while st:
    i=st.pop()
    for j in G.get(i,()):
        if j not in seen: seen.add(j); st.append(j)
for i in range(len(pieces)):
    if i not in seen: print('UNREACHABLE',name(i),round(pieces[i].area,1))
# cores touching unit spaces
from render import cores
for t,c in cores:
    for i,p in enumerate(pieces):
        if lab[i] and 'unit' in lab[i] and p.intersection(c.buffer(0.02)).area>0.001: print('UNIT TOUCHES CORE',t,name(i))
    tp=[i for i in pub if pieces[i].distance(c)<0.02]
    print(t,'touches public:',bool(tp))
print('door problems',probs)
