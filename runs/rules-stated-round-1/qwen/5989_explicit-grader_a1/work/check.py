import json, math, sys
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from shapely.prepared import prep
import design as D
from design import R, w, U, OUTLINE, CORES, CORE_U, FACADE, PLATE, UA, VA, UB, VB
import build as B
from render import Canvas

ROOMS_REQ = {0:2.5,1:3.5,2:2.5,3:3.5,4:5.5,5:5.5}
TGT = {u['unit_index']:u['net_area'] for u in D.INP['programme']}

def minrect(p):
    return p.minimum_rotated_rectangle

def rect_sides(r):
    c = list(r.exterior.coords)
    a = math.dist(c[0],c[1]); b = math.dist(c[1],c[2])
    return min(a,b), max(a,b)

def facade_len(poly, unit, rooms, labels):
    """length of room edge on the outline (within facade thickness) or along own balcony"""
    inner = OUTLINE.buffer(-FACADE-0.02, join_style=2)
    tot = 0.0
    bal = [rooms[i] for i,l in enumerate(labels) if l.get('unit')==unit and l['type']=='balcony' and rooms[i]]
    cs = list(poly.exterior.coords)
    for a,b in zip(cs[:-1],cs[1:]):
        ln = LineString([a,b])
        if ln.length < 0.05: continue
        mid = ln.interpolate(0.5, normalized=True)
        on_out = OUTLINE.boundary.distance(mid) < FACADE+0.05
        on_bal = any(r.distance(mid) < 0.30 for r in bal)
        if on_out or on_bal: tot += ln.length
    return tot

def daylight(poly, unit, rooms, labels):
    """area within 6m of facade with straight line of sight inside room"""
    bal = [rooms[i] for i,l in enumerate(labels) if l.get('unit')==unit and l['type']=='balcony' and rooms[i]]
    fac = []
    cs = list(poly.exterior.coords)
    for a,b in zip(cs[:-1],cs[1:]):
        ln = LineString([a,b]); mid = ln.interpolate(0.5, normalized=True)
        if OUTLINE.boundary.distance(mid) < FACADE+0.05 or any(r.distance(mid)<0.30 for r in bal):
            fac.append(ln)
    if not fac: return 0.0
    minx,miny,maxx,maxy = poly.bounds
    n = 60
    xs = np.linspace(minx,maxx,n); ys=np.linspace(miny,maxy,n)
    dx = (maxx-minx)/n; dy=(maxy-miny)/n
    pp = prep(poly)
    good = 0.0; total=0.0
    for x in xs:
        for y in ys:
            pt = Point(x,y)
            if not pp.contains(pt): continue
            total += dx*dy
            ok=False
            for ln in fac:
                q = ln.interpolate(ln.project(pt))
                if q.distance(pt) <= 6.0 and pp.contains(LineString([pt,q])):
                    ok=True; break
            if ok: good += dx*dy
    return good/total if total>0 else 0

def angles(poly):
    poly = poly.simplify(0.02, preserve_topology=True)
    cs = list(poly.exterior.coords)[:-1]
    n=len(cs); out=[]
    for i in range(n):
        a=np.array(cs[(i-1)%n]); b=np.array(cs[i]); c=np.array(cs[(i+1)%n])
        v1=a-b; v2=c-b
        ang = math.degrees(math.acos(max(-1,min(1,np.dot(v1,v2)/np.linalg.norm(v1)/np.linalg.norm(v2)))))
        out.append(ang)
    return out

def main():
    cells, walls, rooms, labels, parts, drects = B.main()
    print('\n================ CHECKS ================')
    adj = B.adjacency(rooms, drects)
    idx = {labels[i]['type']+'#'+str(i):i for i in range(len(labels))}
    # unlabelled spaces
    lab_poly = [r for r in rooms if r]
    un = []
    for g in parts:
        if not any(g.equals(r) for r in lab_poly): un.append(g)
    print('unlabelled spaces:', [(round(g.area,2), tuple(round(v,1) for v in g.representative_point().coords[0])) for g in un if g.area>0.05])
    # per unit
    units = {}
    for i,l in enumerate(labels):
        if l.get('unit') is None: continue
        units.setdefault(l['unit'], []).append(i)
    problems=[]
    for u, ids in sorted(units.items()):
        cnt = sum(1 for i in ids if labels[i]['type'] in ('bedroom','living')) + 0.5*sum(1 for i in ids if labels[i]['type']=='kitchen')
        net = sum(rooms[i].area for i in ids if labels[i]['type']!='balcony')
        if abs(cnt-ROOMS_REQ[u])>1e-6: problems.append(f'u{u} roomcount {cnt} != {ROOMS_REQ[u]}')
        if not (0.9*TGT[u] <= net <= 1.1*TGT[u]): problems.append(f'u{u} net {net:.1f} out of range')
        for t in ('bathroom','kitchen','living'):
            if not any(labels[i]['type']==t for i in ids): problems.append(f'u{u} missing {t}')
        nb = sum(1 for i in ids if labels[i]['type']=='bedroom')
        nbath = sum(1 for i in ids if labels[i]['type']=='bathroom')
        if nb>=3 and nbath<2: problems.append(f'u{u} needs 2 baths')
        beds = [rooms[i].area for i in ids if labels[i]['type']=='bedroom']
        stores = [rooms[i].area for i in ids if labels[i]['type']=='storeroom']
        if stores and beds and max(stores) > 0.72*min(beds)+1e-9:
            problems.append(f'u{u} store {max(stores):.2f} > 0.72*{min(beds):.2f}')
        liv = max([rooms[i].area for i in ids if labels[i]['type']=='living'])
        for i in ids:
            if labels[i]['type']=='kitchen' and rooms[i].area > liv: problems.append(f'u{u} kitchen>living')
        # connectivity
        seen={ids[0]}; st=[ids[0]]
        while st:
            k=st.pop()
            for j in adj[k]:
                if j in ids and j not in seen: seen.add(j); st.append(j)
        if len(seen)!=len(ids): problems.append(f'u{u} disconnected: {[labels[i]["type"] for i in ids if i not in seen]}')
    # room-level rules
    for i,l in enumerate(labels):
        r = rooms[i]; t=l['type']; u=l.get('unit')
        if r is None: problems.append(f'label {i} unmatched'); continue
        s,L = rect_sides(minrect(r))
        if t in ('bedroom','living'):
            if r.area < 10: problems.append(f'{t} u{u} #{i} area {r.area:.2f} <10')
            if s < 0.37*L-1e-9: problems.append(f'{t} u{u} #{i} proportion {s/L:.3f}')
            fl = facade_len(r,u,rooms,labels)
            if fl < 1.0: problems.append(f'{t} u{u} #{i} facade {fl:.2f} <1')
            if fl*1.4 < r.area/10: problems.append(f'{t} u{u} #{i} glazing {fl*1.4:.2f} < {r.area/10:.2f}')
            dl = daylight(r,u,rooms,labels)
            if dl < 0.5: problems.append(f'{t} u{u} #{i} daylight {dl:.2f}')
        if t in ('bedroom','living','kitchen'):
            aa = angles(r)
            if min(aa) < 45: problems.append(f'{t} u{u} #{i} angle {min(aa):.1f}')
        if t=='kitchen':
            if r.area < 3.2: problems.append(f'kitchen u{u} #{i} area {r.area:.2f}')
            if r.area/minrect(r).area < 0.759: problems.append(f'kitchen u{u} #{i} fill {r.area/minrect(r).area:.3f}')
            if L > 2*s+1e-9: problems.append(f'kitchen u{u} #{i} long/short {L/s:.2f}')
        if t=='bathroom' and r.area < 1.2: problems.append(f'bath u{u} #{i} area {r.area:.2f}')
    for u, ids in units.items():
        baths = [(rooms[i].area,i) for i in ids if labels[i]['type']=='bathroom']
        a,i = max(baths); s,L = rect_sides(minrect(rooms[i]))
        if s < 1.26: problems.append(f'u{u} largest bath width {s:.2f}')
    # alignment
    maindirs=[]
    edges=[]
    oc = list(OUTLINE.exterior.coords)
    tot=0
    for a,b in zip(oc[:-1],oc[1:]):
        L=math.dist(a,b); ang=math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))%90
        edges.append((L,ang)); tot+=L
    for L,ang in edges:
        ssum=sum(l for l,a2 in edges if min(abs(a2-ang),90-abs(a2-ang))<=5)
        if ssum>=0.1*tot: maindirs.append(ang)
    good=0; total=0
    for i,l in enumerate(labels):
        if l.get('unit') is None: continue
        cs=list(rooms[i].exterior.coords)
        for a,b in zip(cs[:-1],cs[1:]):
            L=math.dist(a,b)
            if L<=0.5: continue
            total+=L
            ang=math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]))%90
            if any(min(abs(ang-m),90-abs(ang-m))<=2 for m in maindirs): good+=L
    print(f'alignment {good/total*100:.1f}%  (need 73.2)')
    if good/total < 0.732: problems.append('alignment')
    # circulation (rule 25/26)
    pub = {'corridor','living','dining'}
    for u, ids in units.items():
        ent = [k for k,d in enumerate(B.DOORS) if d['kind']=='entrance']
        # find entrance room
        er = None
        for k,d in enumerate(B.DOORS):
            if d['kind']!='entrance': continue
            touch=[i for i in ids if rooms[i] and rooms[i].distance(drects[k])<0.03]
            if touch: er = touch[0]
        if er is None: problems.append(f'u{u} no entrance'); continue
        if labels[er]['type'] not in pub: problems.append(f'u{u} entrance into {labels[er]["type"]}')
        seen={er}; st=[er]
        while st:
            k=st.pop()
            for j in adj[k]:
                if j in ids and j not in seen and labels[j]['type'] in pub:
                    seen.add(j); st.append(j)
        for i in ids:
            t=labels[i]['type']
            if t in ('balcony','storeroom') or i in seen: continue
            if any(j in seen for j in adj[i]): continue
            if t=='bathroom':
                # allowed via bedroom/other bath if some bath public-reached
                ok=False
                for j in adj[i]:
                    if j in ids and labels[j]['type'] in ('bedroom','bathroom'): ok=True
                if ok and any(labels[j]['type']=='bathroom' and j in seen for j in ids): continue
            problems.append(f'u{u} {t} #{i} not public-reached')
        for i in ids:
            if labels[i]['type']!='bedroom': continue
            for j in adj[i]:
                if j not in ids: continue
                tj=labels[j]['type']
                if tj in pub or tj=='balcony': continue
                if tj in ('bathroom','storeroom'):
                    # must be reached only through this bedroom
                    others=[k for k in adj[j] if k in ids and k!=i]
                    if not others: continue
                problems.append(f'u{u} bedroom #{i} door to {tj} #{j}')
    print('\nPROBLEMS:')
    for p in problems: print('  -',p)
    if not problems: print('  none')
    # render
    c = Canvas(OUTLINE.bounds, scale=20)
    c.fill(OUTLINE,(245,245,245))
    col = {0:(255,230,200),1:(200,230,255),2:(220,255,220),3:(255,220,230),4:(235,220,255),5:(255,250,200)}
    for i,l in enumerate(labels):
        if rooms[i] is None: continue
        cc = col.get(l.get('unit'),(210,210,210))
        if l['type']=='balcony': cc=(200,200,190)
        c.fill(rooms[i], cc)
    for g in un:
        if g.area>0.05: c.fill(g,(255,0,0))
    for t,p in CORES: c.fill(p,(110,110,110))
    for wl in walls:
        if wl['thickness']>0: c.line(wl['path'],(30,30,30),wl['thickness'])
    for dr in drects: c.fill(dr,(255,255,255))
    c.line(list(OUTLINE.exterior.coords),(0,0,0),0.30)
    for i,l in enumerate(labels):
        if rooms[i] is None: continue
        p = rooms[i].representative_point()
        c.text(f"{l.get('unit','-')}{l['type'][0].upper()}", (p.x,p.y), (0,0,0),1)
    c.save('/home/agent/work/layout.png')
    print('rendered layout.png')

if __name__=='__main__':
    main()
