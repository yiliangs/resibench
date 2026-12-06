import sys,json,math
sys.path.insert(0,'/home/agent/work/tools')
from geo import *
import render
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
import shapely
FAC=0.3
Pl=Polygon(outline)
FC=Pl.buffer(-FAC/2,join_style=2)  # facade centreline polygon
def F(p,q):
    """extend from p in direction of q to facade centreline (first hit beyond p)"""
    dx,dy=q[0]-p[0],q[1]-p[1]; L=math.hypot(dx,dy); dx/=L; dy/=L
    ray=LineString([p,(p[0]+dx*60,p[1]+dy*60)])
    inter=ray.intersection(FC.exterior)
    pts=[]
    geoms=getattr(inter,'geoms',[inter])
    for g in geoms:
        if g.is_empty: continue
        for c in g.coords: pts.append(c)
    pts=[c for c in pts if math.hypot(c[0]-p[0],c[1]-p[1])>1e-6]
    pts.sort(key=lambda c:math.hypot(c[0]-p[0],c[1]-p[1]))
    return pts[0]
def tow(p):
    x,y=Rinv(p); return [round(x,2),round(y,2)]
UNITCOL=[(230,120,120),(120,200,120),(120,150,230),(230,200,100),(200,120,220)]
def build(walls,labels,doors,fn='/home/agent/work/layout.json',png='/home/agent/work/plan.png',W=36,H=24,quiet=False):
    out={"facade":FAC,"walls":[],"labels":[],"doors":[]}
    for w in walls:
        out["walls"].append({"path":[tow(p) for p in w[0]],"thickness":w[1]})
    for l in labels:
        d={"at":tow(l[0]),"type":l[1]}
        if len(l)>2 and l[2] is not None: d["unit"]=l[2]
        out["labels"].append(d)
    for dd in doors:
        out["doors"].append({"at":tow(dd[0]),"width":dd[1],"kind":dd[2]})
    json.dump(out,open(fn,'w'))
    return check(out,png,W,H,quiet)
def check(out,png,W,H,quiet=False):
    O=Polygon(d['outline']); fac=out['facade']
    inner=O.buffer(-fac,join_style=2)
    coresW=[Polygon(c['polygon']) for c in d['cores']]
    wb=[]
    for w in out['walls']:
        t=max(w['thickness'],0.002)
        ls=LineString(w['path'])
        wb.append(ls.buffer(t/2,cap_style=2,join_style=2))
        # joints: add square patches at endpoints? emulate: buffer endpoints with square of t/2
        for p in (w['path'][0],w['path'][-1]):
            wb.append(Point(p).buffer(t/2,cap_style=3))
    WU=unary_union(wb)
    for i,c in enumerate(coresW):
        ov=WU.intersection(c).area
        if ov>0.02 and not quiet:
            for wi,(w,b) in enumerate(zip(out['walls'],wb[::3])):
                o2=LineString(w['path']).buffer(max(w['thickness'],0.002)/2,cap_style=2,join_style=2).intersection(c).area
                if o2>0.005: print('WALL overlaps core',i,wi,round(o2,3),[Rf(Point(p)) for p in w['path']])
    free=inner.difference(unary_union(coresW)).difference(WU)
    faces=list(getattr(free,'geoms',[free]))
    lab={}
    for li,l in enumerate(out['labels']):
        pt=Point(l['at']); found=None
        for fi,f in enumerate(faces):
            if f.contains(pt): found=fi;break
        if found is None: print('LABEL not in face',l); continue
        if found in lab: print('TWO labels in face',l,out['labels'][lab[found]])
        lab[found]=li
    unitA={}; rooms=[]
    for fi,f in enumerate(faces):
        if fi not in lab:
            if f.area>0.3: print('UNLABELLED face area',round(f.area,2),[round(v,1) for v in Rf(f.representative_point())])
            continue
        l=out['labels'][lab[fi]]
        u=l.get('unit')
        rooms.append((u,l['type'],round(f.area,2),fi))
        if l['type']!='balcony' and u is not None: unitA[u]=unitA.get(u,0)+f.area
    # connectivity
    import collections
    adj=collections.defaultdict(set)
    # zero thickness
    for w in out['walls']:
        if w['thickness']==0:
            ls=LineString(w['path'])
            for k in range(len(w['path'])-1):
                a,b=w['path'][k],w['path'][k+1]
                m=((a[0]+b[0])/2,(a[1]+b[1])/2); dx,dy=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dy); nx,ny=-dy/L,dx/L
                for s in [0.1,0.3,0.5]:
                  for tt in [0.5,0.25,0.75]:
                    m=(a[0]+(b[0]-a[0])*tt,a[1]+(b[1]-a[1])*tt)
                    f1=findf(faces,(m[0]+nx*0.05,m[1]+ny*0.05)); f2=findf(faces,(m[0]-nx*0.05,m[1]-ny*0.05))
                    if f1 is not None and f2 is not None and f1!=f2: adj[f1].add(f2); adj[f2].add(f1)
    coreface=-1
    doorinfo=[]
    for dd in out['doors']:
        p=dd['at']
        # find wall containing
        best=None
        for w in out['walls']:
            if w['thickness']==0: continue
            for k in range(len(w['path'])-1):
                a,b=w['path'][k],w['path'][k+1]
                seg=LineString([a,b]); dist=seg.distance(Point(p))
                if dist<=w['thickness']/2+0.01 and (best is None or dist<best[0]): best=(dist,a,b,w['thickness'])
        if best is None:
            # facade?
            print('DOOR not in wall',dd); continue
        _,a,b,t=best
        dx,dy=b[0]-a[0],b[1]-a[1]; L=math.hypot(dx,dy); nx,ny=-dy/L,dx/L
        # project p onto line
        s=((p[0]-a[0])*dx+(p[1]-a[1])*dy)/L
        if s-dd['width']/2< -0.01 or s+dd['width']/2>L+0.01: print('DOOR exceeds wall seg',dd)
        sides=[]
        for sg in (1,-1):
            q=(p[0]+sg*nx*(t/2+0.06),p[1]+sg*ny*(t/2+0.06))
            f=findf(faces,q)
            if f is None:
                if any(c.buffer(0.08).contains(Point(q)) for c in coresW): f=coreface
            sides.append(f)
        doorinfo.append((dd,sides))
        if None in sides: print('DOOR side unresolved',dd,sides); continue
        adj[sides[0]].add(sides[1]); adj[sides[1]].add(sides[0])
    for fi,li in lab.items():
        l=out['labels'][li]
        if l.get('unit') is None and any(faces[fi].distance(c)<0.03 for c in coresW):
            adj[fi].add(coreface); adj[coreface].add(fi)
    # check doors per unit
    # reachability from core
    seen={coreface}; st=[coreface]
    while st:
        x=st.pop()
        for y in adj[x]:
            if y not in seen: seen.add(y); st.append(y)
    for u,t,a,fi in rooms:
        if fi not in seen: print('UNREACHABLE',u,t,a)
    # entrances
    for dd,sides in doorinfo:
        us=[]
        for s in sides:
            if s==coreface or s is None: us.append('core'); continue
            l=out['labels'][lab[s]] if s in lab else None
            us.append(('pub' if l and l.get('unit') is None else l.get('unit')) if l else 'none')
        ent=(us[0]!=us[1])
        if ent!=(dd['kind']=='entrance'): print('DOOR kind mismatch',dd,us)
    if not quiet:
        for u in sorted(unitA): 
            print('unit',u,'net',round(unitA[u],1),'target',d['programme'][u]['net_area'],'rooms:',sorted([(t,a) for uu,t,a,fi in rooms if uu==u]))
        print('public',[(t,a) for uu,t,a,fi in rooms if uu is None])
    # render local
    polys=[(render_g(inner.difference(free).difference(unary_union(coresW))),(70,70,70))]
    for c in coresW: polys.append((render_g(c),(170,90,90)))
    for u,t,a,fi in rooms:
        col=(200,200,200) if u is None else UNITCOL[u]
        if t=='balcony': col=tuple(min(255,c+60) for c in col)
        if t in('bathroom','storeroom'): col=tuple(int(c*0.8) for c in col)
        polys.append((render_g(faces[fi]),col))
    for dd,sides in doorinfo:
        polys.append((render_g(Point(dd['at']).buffer(dd['width']/2)), (255,255,0) if dd['kind']=='room' else (0,200,255)))
    texts=[]
    for u,t,a,fi in rooms:
        c=Rf(faces[fi].representative_point())
        texts.append((c[0]-0.5,c[1],f"{ {'living':'l','kitchen':'k','dining':'d','bedroom':'b','bathroom':'h','corridor':'c','storeroom':'s','balcony':'y'}[t]}{'p' if u is None else u}",(0,0,0)))
        texts.append((c[0]-0.5,c[1]-0.35,f"{a:.1f}",(0,0,0)))
    render.render(png,polys,texts=texts,W=W,H=H)
    return unitA
def findf(faces,q):
    pt=Point(q)
    for fi,f in enumerate(faces):
        if f.contains(pt): return fi
    return None
def Rf(pt):
    return R((pt.x,pt.y))
def render_g(g):
    return shapely.transform(g, lambda a: __import__('numpy').array([R(p) for p in a]))
