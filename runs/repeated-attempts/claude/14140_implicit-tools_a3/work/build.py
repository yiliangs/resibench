import json,math,sys
from inp import outline,cores
from shapely.geometry import Polygon,LineString,Point,mapping
from shapely.ops import unary_union
ang=math.atan2(20.66-6.64,9.21-0.0); c,s=math.cos(ang),math.sin(ang); O=(0.0,6.64)
def toG(p):
    u,w=p; v=-w
    return [round(O[0]+u*c-v*s,2), round(O[1]+u*s+v*c,2)]
def toL(p):
    x,y=p[0]-O[0],p[1]-O[1]
    return (x*c+y*s, -(-x*s+y*c))
F=0.3
W=[]  # (path, t)
L=[]  # (pt,type,unit)
D=[]  # (pt,width,kind)
def wall(t,*pts): W.append(([list(p) for p in pts],t))
def lab(p,typ,unit=None): L.append((p,typ,unit))
def door(p,wd=0.8,kind='room'): D.append((p,wd,kind))
exec(open('spec.py').read())
out={"facade":F,"walls":[{"path":[toG(p) for p in pts],"thickness":t} for pts,t in W],
     "labels":[dict(at=toG(p),type=ty,**({"unit":u} if u is not None else {})) for p,ty,u in L],
     "doors":[{"at":toG(p),"width":wd,"kind":k} for p,wd,k in D]}
json.dump(out,open('layout.json','w'))
# ---- check in global coords
G=json.load(open('layout.json'))
P=Polygon(G and outline)
inner=P.buffer(-F,join_style=2)
solids=[]
zero=[]
for w in G['walls']:
    ls=LineString(w['path'])
    if w['thickness']==0: zero.append(ls.buffer(0.005,cap_style=2,join_style=2))
    else: solids.append(ls.buffer(w['thickness']/2,cap_style=2,join_style=2))
cp=[Polygon(k['polygon']) for k in cores]
free=inner.difference(unary_union(solids+cp+zero))
pieces=list(free.geoms) if hasattr(free,'geoms') else [free]
res={}
tot={}
for lb in G['labels']:
    pt=Point(lb['at']); hit=[g for g in pieces if g.contains(pt)]
    if not hit: print("LABEL MISS",lb); continue
    g=hit[0]; key=id(g)
    if key in res: print("DUP LABEL",lb,res[key][0])
    res[key]=(lb,g)
for k,(lb,g) in res.items():
    u=lb.get('unit','pub'); tot[u]=tot.get(u,0)+(g.area if lb['type']!='balcony' else 0)
    cx,cy=toL(g.centroid.coords[0]); 
    print(f"{str(u):4} {lb['type']:10} {g.area:6.1f}  at L({cx:.1f},{cy:.1f})")
for g in pieces:
    if id(g) not in res and g.area>0.3: 
        cx,cy=toL(g.centroid.coords[0]); print("UNLABELLED",round(g.area,2),f"L({cx:.1f},{cy:.1f})")
print({k:round(v,1) for k,v in tot.items()})
# doors: check each door's wall and adjacent spaces
lbl_of={}
for k,(lb,g) in res.items(): lbl_of[k]=lb
for d in G['doors']:
    pt=Point(d['at'])
    near=[(lbl_of[id(g)]['type'],lbl_of[id(g)].get('unit','pub')) for g in pieces if id(g) in res and g.distance(pt)<0.2]
    print("door",d['kind'],[round(x,1) for x in toL(d['at'])],near)
# ascii render local
if '-a' in sys.argv:
    sx,sy=0.25,0.5
    rows=[]
    for j in range(int(14/sy)):
        row=''
        for i in range(int(41/sx)):
            u,w=i*sx+sx/2,j*sy+sy/2
            gp=Point(toG((u,w)))
            ch=' '
            if P.contains(gp):
                ch='#'
                for k,(lb,g) in res.items():
                    if g.contains(gp):
                        t=lb['type']; ch={'living':'L','kitchen':'K','dining':'d','bedroom':'B','bathroom':'b','corridor':'c','storeroom':'s','balcony':'o'}[t]
                        if 'unit' not in lb: ch='P'
                        else: ch=ch if lb['unit']%2==0 else ch.lower() if ch.isupper() else ch.upper()
                if any(cc.contains(gp) for cc in cp): ch='X'
            row+=ch
        rows.append(row)
    print('\n'.join(rows))
for k,(lb,g) in res.items():
    if 'unit' in lb:
        for cc,kk in zip(cp,cores):
            if g.distance(cc)<0.02: print("TOUCH CORE",lb,kk['type'],round(g.distance(cc),3))
