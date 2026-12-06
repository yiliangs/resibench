import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union

data = json.load(open('input.json'))
lay = json.load(open('layout.json'))
plate = Polygon(data['outline'])
cores = [Polygon(c['polygon']) for c in data['cores']]
fac = lay['facade']
inner = plate.buffer(-fac)
from shapely.ops import split
wallbands, zerolines = [], []
for w in lay['walls']:
    ls = LineString(w['path'])
    if w['thickness'] > 0: wallbands.append(ls.buffer(w['thickness']/2, cap_style=1, join_style=1))
    else: zerolines.append(ls)
free = inner.difference(unary_union(wallbands)).difference(unary_union(cores))
parts = [free] if isinstance(free, Polygon) else list(free.geoms)
for zl in zerolines:
    nxt = []
    for p in parts:
        if p.intersects(zl):
            nxt.extend([g for g in split(p, zl).geoms if g.area > 1e-6])
        else: nxt.append(p)
    parts = nxt
spaces = []
for p in parts:
    if p.area < 0.02: continue
    lab = next((l for l in lay['labels'] if p.contains(Point(l['at']))), None)
    if lab: spaces.append((lab, p))

def minrect(poly):
    coords = np.array(poly.exterior.coords)
    best = None
    for deg in np.arange(0, 90, 1.0):
        a = math.radians(deg)
        R = np.array([[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]])
        rc = coords @ R.T
        w = rc[:,0].max()-rc[:,0].min(); h = rc[:,1].max()-rc[:,1].min()
        ar = w*h
        if best is None or ar < best[0]: best = (ar, min(w,h), max(w,h))
    return best  # area, short, long

def facade_edges(poly):
    out = []
    cs = list(poly.exterior.coords)
    for a, b in zip(cs, cs[1:]):
        m = ((a[0]+b[0])/2, (a[1]+b[1])/2)
        if plate.exterior.distance(Point(m)) <= fac + 0.06:
            out.append((a, b))
    return out

def angles(poly):
    cs = list(poly.exterior.coords)[:-1]
    n = len(cs); res = []
    for i in range(n):
        p0 = np.array(cs[(i-1)%n]); p1 = np.array(cs[i]); p2 = np.array(cs[(i+1)%n])
        v1 = p0-p1; v2 = p2-p1
        c = np.dot(v1,v2)/np.linalg.norm(v1)/np.linalg.norm(v2)
        res.append(math.degrees(math.acos(max(-1,min(1,c)))))
    return res

MAIN = 60.5  # deg mod 90
tot_len = 0; ok_len = 0
print('rule 12/14/19/20/21/22/17 checks:')
for lab, poly in spaces:
    t = lab['type']; u = lab.get('unit')
    if t in ('bedroom','living'):
        ar, s, l = minrect(poly)
        fe = facade_edges(poly)
        flen = sum(math.dist(a,b) for a,b in fe)
        # daylight sampling
        minx,miny,maxx,maxy = poly.bounds
        tot=0; day=0
        xs = np.arange(minx+0.15, maxx, 0.3); ys = np.arange(miny+0.15, maxy, 0.3)
        for x in xs:
            for y in ys:
                pt = Point(x,y)
                if not poly.contains(pt): continue
                tot += 1
                good = False
                for a,b in fe:
                    ls = LineString([a,b])
                    d = ls.distance(pt)
                    if d <= 6.0:
                        np_ = ls.interpolate(ls.project(pt))
                        if poly.covers(LineString([(x,y),(np_.x,np_.y)])):
                            good = True; break
                if good: day += 1
        frac = day/max(1,tot)
        probs = []
        if poly.area < 10: probs.append('AREA<10')
        if s < 0.37*l: probs.append(f'PROP {s/l:.3f}')
        if flen < 1.0: probs.append('FACADE<1')
        if flen*1.4 < poly.area/10: probs.append('GLAZING')
        if frac < 0.5: probs.append(f'DAYLIGHT {frac:.2f}')
        if min(angles(poly)) < 45: probs.append('ANGLE')
        print(f'  u{u} {t:8s} area {poly.area:6.2f} rect {s:.2f}x{l:.2f} fac {flen:5.2f} day {frac:.2f} {" ".join(probs) if probs else "OK"}')
    if t == 'kitchen':
        ar, s, l = minrect(poly)
        probs = []
        if poly.area < 3.2: probs.append('AREA<3.2')
        if poly.area/ar < 0.759: probs.append('FILL')
        if min(angles(poly)) < 45: probs.append('ANGLE')
        print(f'  u{u} kitchen  area {poly.area:6.2f} rect {s:.2f}x{l:.2f} fill {poly.area/ar:.3f} {" ".join(probs) if probs else "OK"}')
    if t == 'bathroom':
        ar, s, l = minrect(poly)
        print(f'  u{u} bath     area {poly.area:6.2f} short {s:.2f} {"OK" if poly.area>=1.2 and s>=1.26 else "***"}')
    # rule 17 edge alignment (unit rooms only, edges > 0.5)
    if u is not None:
        cs = list(poly.exterior.coords)
        for a,b in zip(cs, cs[1:]):
            L = math.dist(a,b)
            if L <= 0.5: continue
            ang = math.degrees(math.atan2(b[1]-a[1], b[0]-a[0])) % 90
            d = min(abs(ang-MAIN), 90-abs(ang-MAIN))
            tot_len += L
            if d <= 2.0: ok_len += L
print(f'rule 17 alignment: {ok_len/tot_len*100:.1f}% (need 73.2)')

# rule 24 storeroom
for u in range(6):
    beds = [p.area for l,p in spaces if l.get('unit')==u and l['type']=='bedroom']
    stores = [p.area for l,p in spaces if l.get('unit')==u and l['type']=='storeroom']
    if stores and beds:
        print(f'rule 24 u{u}: store {max(stores):.2f} <= {0.72*min(beds):.2f} {"OK" if max(stores)<=0.72*min(beds) else "***"}')
