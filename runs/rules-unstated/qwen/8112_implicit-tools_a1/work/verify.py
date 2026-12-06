import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPoint
from shapely.ops import unary_union, split

lay = json.load(open('/home/agent/work/layout.json'))
OUT = [[1.73,10.64],[1.87,10.82],[3.65,13.21],[5.32,12.21],[9.42,17.69],[9.98,18.45],[8.53,19.79],[10.43,22.32],[10.58,22.52],[12.14,24.6],[12.48,25.07],[12.9,24.82],[14.1,24.1],[14.74,24.95],[18.83,30.42],[18.82,30.42],[17.34,31.69],[19.13,34.08],[19.2,34.18],[20.97,36.54],[22.62,35.55],[22.86,35.87],[31.7,29.26],[31.71,29.27],[31.97,29.08],[29.5,25.78],[29.25,25.97],[29.24,25.97],[29.14,26.05],[28.79,26.32],[26.25,22.92],[24.79,20.97],[20.83,15.68],[20.43,15.13],[16.01,9.21],[15.02,7.89],[14.58,7.3],[12.01,3.87],[12.73,3.34],[12.59,3.16],[12.6,3.14],[10.45,0.26],[10.44,0.26],[10.25,0.0],[3.64,4.95],[1.48,6.56],[1.47,6.55],[1.22,6.73],[1.42,7.0],[0.96,7.43],[0.0,8.32]]
CORES = [[[11.09,11.76],[15.21,8.68],[13.87,6.89],[9.75,9.97]],[[25.08,21.89],[20.93,24.99],[22.3,26.82],[26.45,23.71]]]
outline = Polygon(OUT); cores=[Polygon(c) for c in CORES]
F = lay['facade']
assert F<=0.45
bands=[]; segs=[]
for w in lay['walls']:
    assert w['thickness']<=0.45
    ls=LineString(w['path']); segs.append((ls,w['thickness']))
    if w['thickness']>0: bands.append(ls.buffer(w['thickness']/2,cap_style=2,join_style=2))
    for p in w['path']:
        assert outline.contains(Point(p)) or outline.boundary.distance(Point(p))<0.02, ("wall endpoint outside",p)
facade_band=outline.difference(outline.buffer(-F,join_style=2))
obst=unary_union([facade_band]+bands+cores)
free=outline.difference(obst)
pieces=[free]
for ls,t in segs:
    if t==0:
        nxt=[]
        for p in pieces:
            try: nxt.extend(split(p,ls).geoms)
            except Exception: nxt.append(p)
        pieces=nxt
faces=[]
for p in pieces:
    for g in (p.geoms if p.geom_type=='MultiPolygon' else [p]):
        if g.area>1e-6: faces.append(g)
lab=[]
for L in lay['labels']:
    pt=Point(L['at'])
    hit=[i for i,f in enumerate(faces) if f.contains(pt)]
    assert len(hit)==1, ("label not in exactly one face",L,hit)
    lab.append((hit[0],L['type'],L.get('unit')))
face_label={i:(t,u) for i,t,u in lab}
assert len(face_label)==len(faces), ("unlabeled face", len(faces)-len(face_label))
# unit areas
areas={}
for i,(t,u) in face_label.items():
    if u is not None: areas[u]=areas.get(u,0)+faces[i].area
tgt={0:54,1:45,2:53,3:54,4:53,5:44}
for u in range(6):
    print(f"unit {u}: {areas[u]:.2f} / {tgt[u]} ({100*(areas[u]-tgt[u])/tgt[u]:+.1f}%)")
    types=sorted(t for i,(t,uu) in face_label.items() if uu==u)
    assert types.count('living')==1 and types.count('bedroom')==1 and types.count('kitchen')==1, (u,types)
    assert 'bathroom' in types
# doors: on a wall, connect two faces (or core)
def side_face(pt, nx, ny, dist):
    q=Point(pt[0]+nx*dist, pt[1]+ny*dist)
    for i,f in enumerate(faces):
        if f.contains(q): return ('face',i)
    for j,c in enumerate(cores):
        if c.contains(q) or c.boundary.distance(q)<0.02: return ('core',j)
    if facade_band.contains(q): return ('facade',None)
    return (None,None)
adj={i:set() for i in range(len(faces))}
core_conn=set()
for d in lay['doors']:
    pt=d['at']; best=None
    for ls,t in segs:
        if t==0: continue
        dist=ls.distance(Point(pt))
        proj=ls.interpolate(ls.project(Point(pt)))
        if dist<0.03 and proj.distance(Point(pt))<0.03:
            if best is None or dist<best[0]: best=(dist,ls,t,proj)
    assert best, ("door not on wall",d)
    dist,ls,t,proj=best
    # door extent within wall line
    p=ls.project(Point(pt)); L=ls.length
    assert p-d['width']/2>-0.15 and p+d['width']/2<L+0.15, ("door overruns wall",d,p,L)
    # direction
    eps=0.01
    a=ls.interpolate(max(0,p-eps)); b=ls.interpolate(min(L,p+eps))
    dx,dy=b.x-a.x,b.y-a.y; n=math.hypot(dx,dy); nx,ny=-dy/n,dx/n
    off=t/2+0.06
    s1=side_face(pt,nx,ny,off); s2=side_face(pt,-nx,-ny,off)
    def node(s):
        if s[0]=='face': return ('f',s[1])
        if s[0]=='core': return ('c',s[1])
        return s
    n1,n2=node(s1),node(s2)
    if d['kind']=='entrance':
        ok=(n1[0]=='f' and n2[0] in ('f','c')) or (n2[0]=='f' and n1[0] in ('f','c'))
        assert ok, ("entrance door sides",d,s1,s2)
        # one side must be public corridor or core, other a unit
        pub=lambda n: n[0]=='c' or (n[0]=='f' and face_label.get(n[1],(None,None))[1] is None)
        assert (pub(n1) and n2[0]=='f' and face_label[n2[1]][1] is not None) or (pub(n2) and n1[0]=='f' and face_label[n1[1]][1] is not None), ("entrance not unit<->public",d,s1,s2)
    else:
        assert n1[0]=='f' and n2[0]=='f', ("room door sides",d,s1,s2)
        assert face_label[n1[1]][1]==face_label[n2[1]][1], ("room door crosses units",d)
    if n1[0]=='f' and n2[0]=='f':
        adj[n1[1]].add(n2[1]); adj[n2[1]].add(n1[1])
    if n1[0]=='c' or n2[0]=='c': core_conn.add(n1 if n1[0]=='f' else n2)
# open-plan connections across zero-thickness lines
for ls,t in segs:
    if t!=0: continue
    L=ls.length; n=max(2,int(L/0.2))
    for k in range(n+1):
        p=ls.interpolate(L*k/n)
        eps=0.01
        a=ls.interpolate(max(0,L*k/n-eps)); b=ls.interpolate(min(L,L*k/n+eps))
        dx,dy=b.x-a.x,b.y-a.y; nn=math.hypot(dx,dy)
        if nn==0: continue
        nx,ny=-dy/nn,dx/nn
        f1=f2=None
        for i,f in enumerate(faces):
            if f.contains(Point(p.x+nx*0.06,p.y+ny*0.06)): f1=i
            if f.contains(Point(p.x-nx*0.06,p.y-ny*0.06)): f2=i
        if f1 is not None and f2 is not None and f1!=f2:
            adj[f1].add(f2); adj[f2].add(f1)
# connectivity per unit: entrance face reaches all unit faces
ent={}
for d in lay['doors']:
    if d['kind']!='entrance': continue
    pt=d['at']
    for ls,t in segs:
        if t>0 and ls.distance(Point(pt))<0.03:
            p=ls.project(Point(pt)); eps=0.01
            a=ls.interpolate(max(0,p-eps)); b=ls.interpolate(min(ls.length,p+eps))
            dx,dy=b.x-a.x,b.y-a.y; n=math.hypot(dx,dy); nx,ny=-dy/n,dx/n
            for sgn in (1,-1):
                q=Point(pt[0]+sgn*nx*(t/2+0.06),pt[1]+sgn*ny*(t/2+0.06))
                for i,f in enumerate(faces):
                    if f.contains(q) and face_label[i][1] is not None:
                        ent.setdefault(face_label[i][1],set()).add(i)
            break
for u in range(6):
    assert u in ent, ("no entrance",u)
    uf={i for i,(t,uu) in face_label.items() if uu==u}
    seen=set(); stack=list(ent[u])
    while stack:
        x=stack.pop()
        if x in seen or x not in uf: continue
        seen.add(x); stack.extend(adj[x]-seen)
    assert seen==uf, ("unit unreachable rooms",u,uf-seen)
# public corridors touch cores
pubf=[i for i,(t,u) in face_label.items() if u is None]
for i in pubf:
    assert any(faces[i].distance(c)<0.05 for c in cores), ("public corridor not touching core",i)
# coverage
unlab=sum(faces[i].area for i in range(len(faces)) if i not in face_label)
print("unlabeled area:",round(unlab,3),"coverage:",round(100*(outline.area-unlab)/outline.area,2),"%")
print("ALL CHECKS PASSED")

# SVG render
sc=14
svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{33*sc}" height="{38*sc}" viewBox="-1 -1 33 38">']
svg.append(f'<polygon points="{" ".join(f"{x},{37-y}" for x,y in OUT)}" fill="#f5f0e8" stroke="#333" stroke-width="0.08"/>')
svg.append(f'<polygon points="{" ".join(f"{x},{37-y}" for x,y in OUT)}" fill="none" stroke="#888" stroke-width="{F}" stroke-opacity="0.5"/>')
for c in CORES:
    svg.append(f'<polygon points="{" ".join(f"{x},{37-y}" for x,y in c)}" fill="#bbb" stroke="#555" stroke-width="0.05"/>')
for w in lay['walls']:
    pts=" ".join(f"{x},{37-y}" for x,y in w['path'])
    svg.append(f'<polyline points="{pts}" fill="none" stroke="#222" stroke-width="{max(w["thickness"],0.03)}"/>')
cols={'living':'#ffe9a8','kitchen':'#c8e6c9','bedroom':'#bbdefb','bathroom':'#e1bee7','corridor':'#eeeeee','storeroom':'#d7ccc8'}
for L in lay['labels']:
    x,y=L['at']; c=cols.get(L['type'],'#fff')
    svg.append(f'<circle cx="{x}" cy="{37-y}" r="0.25" fill="{c}" stroke="#666" stroke-width="0.03"/>')
    svg.append(f'<text x="{x+0.3}" y="{37-y}" font-size="0.55" fill="#333">{L["type"][:4]}{L.get("unit","")}</text>')
for d in lay['doors']:
    x,y=d['at']
    svg.append(f'<circle cx="{x}" cy="{37-y}" r="0.18" fill="{"red" if d["kind"]=="entrance" else "orange"}"/>')
svg.append('</svg>')
open('/home/agent/work/layout.svg','w').write("".join(svg))
print("svg written")
