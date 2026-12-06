import json, sys, math
import shapely
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
from base import outline, cores
from render import Img
def evaluate(lay, png=None, verbose=True):
    f=lay['facade']
    inner=outline.buffer(-f,join_style=2)
    wb=[]
    for w in lay['walls']:
        if w['thickness']>0:
            wb.append(LineString(w['path']).buffer(w['thickness']/2,cap_style=2,join_style=2))
    W=unary_union(wb) if wb else Polygon()
    C=unary_union([p for t,p in cores])
    free=inner.difference(W).difference(C)
    # zero-thickness splits
    zl=[LineString(w['path']) for w in lay['walls'] if w['thickness']==0]
    faces=list(free.geoms) if hasattr(free,'geoms') else [free]
    if zl:
        from shapely.ops import split
        nf=[]
        for fc in faces:
            g=fc
            for z in zl:
                if g.intersects(z):
                    parts=[]
                    for gg in (g.geoms if hasattr(g,'geoms') else [g]):
                        parts+=list(split(gg,z).geoms)
                    g=MultiPolygon(parts) if len(parts)>1 else parts[0]
            nf+=list(g.geoms) if hasattr(g,'geoms') else [g]
        faces=nf
    faces=[fc for fc in faces if fc.area>0.05]
    lab={}
    issues=[]
    for i,l in enumerate(lay['labels']):
        p=Point(l['at']); hit=[j for j,fc in enumerate(faces) if fc.contains(p)]
        if not hit: issues.append(('label not in face',l)); continue
        j=hit[0]
        if j in lab: issues.append(('two labels in face',l,lay['labels'][lab[j]]))
        lab[j]=i
    units={}
    rooms=[]
    for j,fc in enumerate(faces):
        if j not in lab:
            if fc.area>0.3: issues.append(('unlabeled face',round(fc.area,2),[round(c,2) for c in fc.representative_point().coords[0]]))
            continue
        l=lay['labels'][lab[j]]
        u=l.get('unit','pub')
        if l['type']!='balcony': units[u]=units.get(u,0)+fc.area
        rooms.append((u,l['type'],fc))
    if verbose:
        for u in sorted(units,key=str): print('unit',u,round(units[u],1))
        for u,t,fc in sorted(rooms,key=lambda r:str(r[0])):
            # min width estimate
            mrr=fc.minimum_rotated_rectangle; xs=mrr.exterior.coords
            d=sorted([math.dist(xs[0],xs[1]),math.dist(xs[1],xs[2])])
            fac=fc.buffer(0.35).intersection(outline.exterior.buffer(0.01)).length if True else 0
            print(' ',u,t,round(fc.area,1),'mrr %.1fx%.1f'%(d[0],d[1]),'facade~%.1f'%(fc.buffer(f+0.05).intersection(outline.exterior).length))
        for i in issues: print('ISSUE',i)
    # doors
    G={}
    for d in lay.get('doors',[]):
        p=Point(d['at'])
        ws=[w for w in lay['walls'] if LineString(w['path']).distance(p)<max(w['thickness']/2,0.02)]
        if not ws: print('DOOR NOT IN WALL',d); continue
        w=ws[0]; ls=LineString(w['path'])
        s=ls.project(p); a=ls.interpolate(max(0,s-0.05)); b=ls.interpolate(min(ls.length,s+0.05))
        dx,dy=b.x-a.x,b.y-a.y; n=math.hypot(dx,dy); nx,ny=-dy/n,dx/n
        off=w['thickness']/2+0.15
        sides=[]
        for sg in (1,-1):
            q=Point(p.x+sg*nx*off,p.y+sg*ny*off)
            hit=[j for j,fc in enumerate(faces) if fc.contains(q)]
            sides.append(hit[0] if hit else None)
        nm=[]
        for sdd in sides:
            if sdd is None or sdd not in lab: nm.append(None)
            else:
                l=lay['labels'][lab[sdd]]; nm.append((l.get('unit','pub'),l['type'],sdd))
        for sg,sd in zip((1,-1),sides):
            for k in (-0.5,0.5):
                q=Point(p.x+dx/n*k*d['width']+sg*nx*off,p.y+dy/n*k*d['width']+sg*ny*off)
                hit=[j for j,fc in enumerate(faces) if fc.contains(q)]
                if not hit or hit[0]!=sd: print('DOOR SPAN BLOCKED',d)
        if None in nm: print('DOOR BAD SIDES',d,nm)
        else:
            G.setdefault(nm[0],set()).add(nm[1]); G.setdefault(nm[1],set()).add(nm[0])
            if verbose and False: print('door',d['kind'],nm)
            # door width fit
            # check wall segment length near door is enough
    for z in zl:
        zb=z.buffer(0.05)
        for i in lab:
            for j in lab:
                if i<j and faces[i].intersection(zb).area>0.03 and faces[j].intersection(zb).area>0.03 and faces[i].buffer(0.02).intersection(faces[j].buffer(0.02)).area>0.01:
                    a=lay['labels'][lab[i]]; b=lay['labels'][lab[j]]
                    na=(a.get('unit','pub'),a['type'],i); nb=(b.get('unit','pub'),b['type'],j)
                    G.setdefault(na,set()).add(nb); G.setdefault(nb,set()).add(na)
    # reachability per unit
    for u in units:
        if u=='pub': continue
        rs=[(uu,t,j) for j,(uu,t) in [(j,(lay['labels'][lab[j]].get('unit','pub'),lay['labels'][lab[j]]['type'])) for j in lab] if uu==u]
        start=[n for n in G if n[0]=='pub']
        seen=set(start); st=list(start)
        while st:
            n=st.pop()
            for m in G.get(n,()):
                if m not in seen: seen.add(m); st.append(m)
        miss=[r for r in rs if r not in seen]
        if miss: print('UNREACHABLE unit',u,miss)
    if png:
        im=Img(outline.bounds,24)
        im.fill(outline,(60,60,60))
        cols={'living':(255,220,150),'kitchen':(255,180,120),'dining':(255,200,140),'bedroom':(160,210,255),'bathroom':(150,240,220),'corridor':(230,230,230),'storeroom':(200,180,230),'balcony':(200,255,200)}
        for j,fc in enumerate(faces):
            if j in lab:
                l=lay['labels'][lab[j]]
                c=cols[l['type']] if 'unit' in l else (255,255,140)
            else: c=(255,0,0)
            im.fill(fc,c)
        for t,p in cores: im.fill(p,(120,120,180))
        for d in lay.get('doors',[]):
            im.fill(Point(d['at']).buffer(d['width']/2).intersection(W.buffer(0.01)) if True else None,(255,60,200) if d['kind']=='room' else (0,160,0))
        for j,fc in enumerate(faces):
            if j in lab:
                l=lay['labels'][lab[j]]; rp=fc.representative_point()
                im.text(rp.x,rp.y+0.3,('%s%s'%(l.get('unit','P'),l['type'][:3])),sc=2)
                im.text(rp.x,rp.y-0.3,'%.1f'%fc.area,sc=2)
        im.save(png)
    return units,issues
if __name__=='__main__':
    lay=json.load(open(sys.argv[1])); evaluate(lay,sys.argv[2] if len(sys.argv)>2 else None)
