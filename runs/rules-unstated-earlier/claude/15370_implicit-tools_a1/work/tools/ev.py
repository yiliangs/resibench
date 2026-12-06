import json, sys, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
D=json.load(open('/home/agent/work/input.json'))
O=Polygon(D['outline'])
def corepoly(c):
    p=c['polygon']
    if isinstance(p,dict): return Polygon(p['exterior'],p.get('holes',[]))
    return Polygon(p)
CORES=[corepoly(c) for c in D['cores']]
def evaluate(L, verbose=True):
    f=L['facade']
    inner=O.buffer(-f,join_style=2)
    wp=[]; zero=[]
    for w in L['walls']:
        ls=LineString(w['path'])
        if w['thickness']>0: wp.append(ls.buffer(w['thickness']/2,cap_style=2,join_style=2))
        else: zero.append(ls.buffer(0.002,cap_style=2))
    W=unary_union(wp)
    free=inner.difference(W).difference(unary_union(CORES))
    free2=free.difference(unary_union(zero)) if zero else free
    polys=[g for g in getattr(free2,'geoms',[free2]) if g.area>1e-4]
    lab={}
    issues=[]
    for k,l in enumerate(L['labels']):
        pt=Point(l['at']); hit=[i for i,p in enumerate(polys) if p.contains(pt)]
        if not hit: issues.append(('label in wall/outside',l)); continue
        if hit[0] in lab: issues.append(('two labels one space',l, L['labels'][lab[hit[0]]]))
        lab[hit[0]]=k
    for i,p in enumerate(polys):
        if i not in lab and p.area>0.05: issues.append(('unlabeled',round(p.area,2),p.representative_point().coords[0]))
    # areas
    units={}
    rows=[]
    for i,k in lab.items():
        l=L['labels'][k]; a=polys[i].area
        u=l.get('unit','pub')
        if l['type']!='balcony': units[u]=units.get(u,0)+a
        # facade contact
        fc=polys[i].buffer(0.02).intersection(inner.exterior.buffer(0.03)).area/0.05 if True else 0
        b=polys[i].minimum_rotated_rectangle
        rows.append((str(u),l['type'],round(a,1),round(fc,1),l['at']))
        # core contact
        for c in CORES:
            if polys[i].distance(c)<0.01 and u!='pub': issues.append(('unit touches core',l))
    rows.sort(key=lambda r:r[0])
    if verbose:
        for r in rows: print(r)
    # doors & connectivity
    graph={i:set() for i in lab}
    def space_at(x,y):
        pt=Point(x,y)
        for i,p in enumerate(polys):
            if p.distance(pt)<1e-6: return i
        return None
    for dd in L['doors']:
        x,y=dd['at']; best=None
        for w in L['walls']:
            if w['thickness']==0: continue
            ls=LineString(w['path'])
            dist=ls.distance(Point(x,y))
            if dist<=w['thickness']/2+1e-6 and (best is None or dist<best[0]): best=(dist,w,ls)
        if not best: issues.append(('door not in wall',dd)); continue
        _,w,ls=best
        pr=ls.project(Point(x,y)); p0=ls.interpolate(max(pr-0.01,0)); p1=ls.interpolate(min(pr+0.01,ls.length))
        dx,dy=p1.x-p0.x,p1.y-p0.y; n=math.hypot(dx,dy); nx,ny=-dy/n,dx/n
        off=w['thickness']/2+0.03
        a=space_at(x+nx*off,y+ny*off); b=space_at(x-nx*off,y-ny*off)
        # check door width fits along wall: sample ends
        ok=True
        for s in (-dd['width']/2,dd['width']/2):
            for sg in (1,-1):
                q=(x+dx/n*s+sg*nx*off, y+dy/n*s+sg*ny*off)
                if space_at(*q)!=(a if sg==1 else b): ok=False
        if not ok: issues.append(('door does not fit',dd))
        if a is None or b is None or a==b: issues.append(('door bad sides',dd,a,b)); continue
        if a in graph and b in graph: graph[a].add(b); graph[b].add(a)
        la=L['labels'][lab[a]] if a in lab else None; lb=L['labels'][lab[b]] if b in lab else None
        if la and lb:
            ua,ub=la.get('unit'),lb.get('unit')
            if dd['kind']=='entrance' and not ((ua is None)!=(ub is None)): issues.append(('entrance not unit-public',dd))
            if dd['kind']=='room' and ua!=ub: issues.append(('room door between units',dd))
    # zero walls connect
    for z in zero:
        nb=[i for i in lab if polys[i].distance(z)<0.005]
        for i in nb:
            for j in nb:
                if i!=j and polys[i].intersection(z.buffer(0.01)).length>0.3 and polys[j].intersection(z.buffer(0.01)).length>0.3:
                    if L['labels'][lab[i]].get('unit')==L['labels'][lab[j]].get('unit'):
                        # require shared boundary
                        if polys[i].buffer(0.01).intersection(polys[j].buffer(0.01)).area>0.005:
                            graph[i].add(j)
    pub=[i for i in lab if 'unit' not in L['labels'][lab[i]]]
    seen=set(pub); st=list(pub)
    while st:
        i=st.pop()
        for j in graph[i]:
            if j not in seen: seen.add(j); st.append(j)
    for i in lab:
        if i not in seen: issues.append(('unreachable',L['labels'][lab[i]]))
    # cross-unit adjacency without wall
    for i in lab:
        for j in lab:
            if i<j and polys[i].distance(polys[j])<0.01:
                ui=L['labels'][lab[i]].get('unit','pub'); uj=L['labels'][lab[j]].get('unit','pub')
                if ui!=uj: issues.append(('units touch without wall',L['labels'][lab[i]],L['labels'][lab[j]]))
    if verbose:
        tgt={p['unit_index']:p['net_area'] for p in D['programme']}
        for u in sorted(units,key=str): print('unit',u,round(units[u],1),'target',tgt.get(u))
        for i in issues: print('ISSUE',i)
    return polys,lab,issues

def render_svg(L,polys,lab,fn):
    sc=14; H=58
    out=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{20*sc}" height="{H*sc}">']
    def pts(g): return ' '.join(f'{x*sc:.1f},{(H-y)*sc:.1f}' for x,y in g.exterior.coords)
    out.append(f'<polygon points="{pts(O)}" fill="#ccc"/>')
    cols=['#fdd','#dfd','#ddf','#ffd','#dff','#fdf','#eee']
    for i,p in enumerate(polys):
        u=L['labels'][lab[i]].get('unit',6) if i in lab else 6
        out.append(f'<polygon points="{pts(p)}" fill="{cols[u]}" stroke="#888" stroke-width="0.5"/>')
    for c in CORES: out.append(f'<polygon points="{pts(c)}" fill="#555"/>')
    for i,k in lab.items():
        l=L['labels'][k]; x,y=l['at']
        out.append(f'<text x="{x*sc}" y="{(H-y)*sc}" font-size="9" text-anchor="middle">{l["type"][:4]}{l.get("unit","")} {polys[i].area:.1f}</text>')
    for d in L['doors']:
        x,y=d['at']; out.append(f'<circle cx="{x*sc}" cy="{(H-y)*sc}" r="4" fill="{"red" if d["kind"]=="entrance" else "blue"}"/>')
    out.append('</svg>'); open(fn,'w').write('\n'.join(out))
if __name__=='__main__':
    L=json.load(open(sys.argv[1])); polys,lab,iss=evaluate(L); render_svg(L,polys,lab,'/home/agent/work/tools/plan.svg')
