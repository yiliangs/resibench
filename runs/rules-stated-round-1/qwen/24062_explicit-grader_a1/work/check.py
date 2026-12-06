import json, math, sys
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box, MultiPoint
from shapely.ops import unary_union
from shapely import affinity
sys.path.insert(0, '/home/agent/work')
from convert import convert, wall_poly
import build

DATA = build.DATA
layout = build.layout
outline, interior, parts, rooms, cores, walls = convert(DATA['outline'], DATA['cores'], layout)
OP = Polygon(DATA['outline'])
FAC = layout['facade']

def minrect(poly):
    hull = poly.convex_hull
    if hull.geom_type != 'Polygon':
        return 0, 0
    best = None
    cs = list(hull.exterior.coords)
    for i in range(len(cs)-1):
        a = np.array(cs[i]); b = np.array(cs[i+1])
        d = b-a
        L = np.linalg.norm(d)
        if L < 1e-9: continue
        ang = math.atan2(d[1], d[0])
        r = affinity.rotate(hull, -math.degrees(ang), origin=(0,0))
        x0,y0,x1,y1 = r.bounds
        w,h = x1-x0, y1-y0
        area = w*h
        if best is None or area < best[0]:
            best = (area, min(w,h), max(w,h))
    return best[1], best[2]

# facade edges of each room
ib = interior.boundary
def facade_len(poly):
    inter = poly.boundary.intersection(ib.buffer(0.02))
    return inter.length

def daylight(poly, flen_ok=True):
    fac = poly.boundary.intersection(ib.buffer(0.02))
    if fac.is_empty: return 0.0
    x0,y0,x1,y1 = poly.bounds
    n = 60
    tot = 0; good = 0
    for i in range(n):
        for j in range(n):
            p = Point(x0+(i+0.5)*(x1-x0)/n, y0+(j+0.5)*(y1-y0)/n)
            if not poly.covers(p): continue
            tot += 1
            if fac.distance(p) > 6.0: continue
            # line of sight: sample nearest point on facade
            q = fac.interpolate(fac.project(p))
            seg = LineString([p, q])
            if poly.buffer(0.005).covers(seg):
                good += 1
    return good/max(tot,1)

def angles_ok(poly):
    cs = list(poly.exterior.coords)
    out = []
    n = len(cs)-1
    for i in range(n):
        a = np.array(cs[(i-1)%n]); b = np.array(cs[i]); c = np.array(cs[(i+1)%n])
        v1 = a-b; v2 = c-b
        if np.linalg.norm(v1)<1e-6 or np.linalg.norm(v2)<1e-6: continue
        ang = math.degrees(math.acos(np.clip(np.dot(v1,v2)/np.linalg.norm(v1)/np.linalg.norm(v2),-1,1)))
        # interior angle: determine reflex via orientation
        cross = v1[0]*v2[1]-v1[1]*v2[0]
        # polygon exterior CCW: interior angle = 180 - turn ... use point test
        bis = (v1/np.linalg.norm(v1) + v2/np.linalg.norm(v2))
        if np.linalg.norm(bis) > 1e-9:
            tp = b + bis/np.linalg.norm(bis)*0.02
            if not poly.covers(Point(tp)):
                ang = 360-ang
        out.append(ang)
    return out

MAIN = math.degrees(build.th)
def edge_regularity(polys):
    tot=0.0; ok=0.0
    for poly in polys:
        rings = [poly.exterior] + list(poly.interiors)
        for ring in rings:
            cs = list(ring.coords)
            for i in range(len(cs)-1):
                a=np.array(cs[i]); b=np.array(cs[i+1]); d=b-a
                L=np.linalg.norm(d)
                if L<=0.5: continue
                tot+=L
                ang = math.degrees(math.atan2(d[1],d[0]))
                dev = min(abs((ang-MAIN)%90), 90-abs((ang-MAIN)%90))
                if dev<=2.0: ok+=L
    return ok/max(tot,1e-9), tot

# ---- door graph ----
def door_rooms(d):
    p = np.array(d['at'])
    best=None
    for w in layout['walls']:
        ls = LineString(w['path'])
        dist = ls.distance(Point(p))
        if dist <= w['thickness']/2+0.02:
            if best is None or dist < best[0]:
                best=(dist,w,ls)
    if best is None: return []
    dist,w,ls = best
    t = w['thickness']
    s = ls.project(Point(p))
    # local direction
    eps=0.01
    p1 = ls.interpolate(max(0,s-eps)); p2 = ls.interpolate(min(ls.length,s+eps))
    dvec = np.array([p2.x-p1.x, p2.y-p1.y]); dvec/=np.linalg.norm(dvec)
    nvec = np.array([-dvec[1],dvec[0]])
    hw = d['width']/2
    depth = t/2+0.04
    corners = [p+dvec*hw+nvec*depth, p-dvec*hw+nvec*depth, p-dvec*hw-nvec*depth, p+dvec*hw-nvec*depth]
    rect = Polygon(corners)
    hits=[]
    for r in rooms:
        if r['poly'] is None: continue
        a = r['poly'].intersection(rect).area
        if a > 0.02:
            hits.append((a,r))
    hits.sort(key=lambda x:-x[0])
    return [r for a,r in hits[:2]]

edges=[]
for d in layout['doors']:
    rr = door_rooms(d)
    names = [(r['label']['type'], r['label'].get('unit')) for r in rr]
    edges.append((d,rr))
    print('door %-8s %-5s at %s -> %s' % (d['kind'], d['width'], d['at'], names))

print()
# unit connectivity + circulation
PUB = {'living','dining','corridor'}
for u in range(DATA['units']):
    rs = [r for r in rooms if r['label'].get('unit')==u]
    idx = {id(r):i for i,r in enumerate(rs)}
    adj = {i:set() for i in range(len(rs))}
    for d,rr in edges:
        if len(rr)==2 and all(id(r) in idx for r in rr):
            i,j = idx[id(rr[0])], idx[id(rr[1])]
            adj[i].add(j); adj[j].add(i)
    ent = [ (d,rr) for d,rr in edges if d['kind']=='entrance' and any(r['label'].get('unit')==u for r in rr)]
    start = None
    for d,rr in ent:
        for r in rr:
            if r['label'].get('unit')==u: start = idx[id(r)]
    seen={start}; stack=[start]
    while stack:
        i=stack.pop()
        for j in adj[i]:
            if j not in seen: seen.add(j); stack.append(j)
    missing = [rs[i]['label']['type'] for i in range(len(rs)) if i not in seen]
    # public-only reachability
    pubseen={start}; stack=[start]
    while stack:
        i=stack.pop()
        for j in adj[i]:
            if j not in pubseen and rs[j]['label']['type'] in PUB:
                pubseen.add(j); stack.append(j)
    bad=[]
    for i,r in enumerate(rs):
        t=r['label']['type']
        if t in ('balcony','storeroom'): continue
        if t in PUB:
            if i not in pubseen: bad.append(t)
        else:
            if not any(j in pubseen for j in adj[i]): bad.append(t)
    print('unit',u,'unreachable:',missing,'circulation-bad:',bad)
    # bedroom entry
    for i,r in enumerate(rs):
        if r['label']['type']!='bedroom': continue
            # neighbours
        nb = [rs[j]['label']['type'] for j in adj[i]]
        if any(t not in PUB and t not in ('bathroom','storeroom','balcony') for t in nb):
            print('  bedroom entry problem', nb)

print()
for r in rooms:
    lab=r['label']; poly=r['poly']
    if poly is None:
        print('MISSING', lab); continue
    t=lab['type']
    s,l = minrect(poly)
    fl = facade_len(poly)
    msg = '%-9s u=%s A=%6.2f rect %.2fx%.2f ratio %.2f facade %.2f' % (t,lab.get('unit'),poly.area,s,l,s/l if l else 0,fl)
    if t in ('bedroom','living'):
        dl = daylight(poly)
        aa = angles_ok(poly)
        msg += ' daylight %.2f minang %.0f glazok %s' % (dl, min(aa), fl*1.4 >= poly.area/10)
        if s < 0.37*l: msg += ' PROPORTION!'
        if fl < 1.0: msg += ' NOWINDOW!'
        if dl < 0.5: msg += ' DAYLIGHT!'
        if min(aa) < 45: msg += ' ANGLE!'
    if t=='kitchen':
        msg += ' fill %.2f' % (poly.area/(s*l))
        aa=angles_ok(poly)
        if min(aa)<45: msg += ' ANGLE!'
        if poly.area/(s*l) < 0.759: msg += ' KITCHENSHAPE!'
        if l > 2*s: msg += ' KITCHENPROP!'
    if t=='living':
        op = poly.buffer(-0.75).buffer(0.75)
        comps = [g for g in (op.geoms if op.geom_type=='MultiPolygon' else [op]) if g.area>=4.0]
        if len(comps)>1: msg += ' PINCHED(%d)'%len(comps)
    print(msg)

polys=[r['poly'] for r in rooms if r['poly'] is not None and r['label'].get('unit') is not None]
frac,tot = edge_regularity(polys)
print('edge regularity %.3f of %.1f m' % (frac,tot))
