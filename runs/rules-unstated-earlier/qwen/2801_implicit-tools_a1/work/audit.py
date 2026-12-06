import json, math
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union, split
from geom import OUT, DATA
L = json.load(open('/home/agent/work/layout.json')); FAC = L['facade']
interior = OUT.buffer(-FAC, join_style=2); fb = OUT.difference(interior)
wp = []; zl = []; wi = []
for w in L['walls']:
    ln = LineString(w['path']); th = w['thickness']; wi.append((ln, th, w))
    if th > 0: wp.append(ln.buffer(th/2, cap_style=2, join_style=2))
    else: zl.append(ln)
cores = [Polygon(p) if not isinstance(p, dict) else Polygon(p['exterior'], p.get('holes', [])) for p in [c['polygon'] for c in DATA['cores']]]
free = OUT.difference(unary_union(wp + cores + [fb]))
pieces = list(free.geoms) if hasattr(free, 'geoms') else [free]
final = []
for poly in pieces:
    st = [poly]
    for z in zl:
        nx = []
        for pp in st:
            if pp.intersects(z):
                try: nx.extend([g for g in split(pp, z).geoms if g.area > 1e-6])
                except: nx.append(pp)
            else: nx.append(pp)
        st = nx
    final.extend(st)
spaces = []
for poly in final:
    lab = next((lb for lb in L['labels'] if poly.covers(Point(lb['at']))), None)
    spaces.append((poly, lab))

print('=== room sizes (area / min inscribed width approx) ===')
small = []
for poly, lab in spaces:
    if not lab: continue
    # approximate min width: largest erosion that stays non-empty
    w = 0.0
    for r in [0.5,0.6,0.7,0.8,0.9,1.0,1.1,1.2,1.4,1.6,1.8,2.0,2.5,3.0]:
        if not poly.buffer(-r).is_empty: w = r
    tag = '%s u%s' % (lab['type'], lab.get('unit','P'))
    if poly.area < 2.0 or w < 0.9:
        small.append((tag, round(poly.area,2), w))
    print('  %-14s area %6.2f  minwidth~%.1f' % (tag, poly.area, w))
print('SMALL/THIN rooms:', small if small else 'none')

print('=== door fit on wall segments ===')
# gather doors per wall segment
segdoors = {}
problems = []
for d in L['doors']:
    p = Point(d['at'])
    cand = [(ln, th, w) for ln, th, w in wi if ln.distance(p) < 0.06 and th > 0]
    placed = False
    for ln, th, w in cand:
        cs = list(ln.coords)
        for i in range(len(cs)-1):
            a = Point(cs[i]); b = Point(cs[i+1])
            seg = LineString([cs[i], cs[i+1]])
            if seg.distance(p) > 0.06: continue
            dx, dy = cs[i+1][0]-cs[i][0], cs[i+1][1]-cs[i][1]
            seglen = math.hypot(dx, dy)
            t = ((p.x-cs[i][0])*dx + (p.y-cs[i][1])*dy)/seglen
            half = d['width']/2
            if t - half < -0.02 or t + half > seglen + 0.02:
                problems.append(('door exceeds segment', d, round(t,2), round(seglen,2)))
            key = (id(ln), i)
            segdoors.setdefault(key, []).append((t-half, t+half, d))
            placed = True
            break
        if placed: break
    if not placed:
        problems.append(('door not on positive wall', d))
for key, ds in segdoors.items():
    ds.sort()
    for i in range(len(ds)-1):
        if ds[i][1] > ds[i+1][0] + 0.02:
            problems.append(('overlapping doors', ds[i][2]['at'], ds[i+1][2]['at']))
print('door problems:', problems if problems else 'none')
print('total doors', len(L['doors']), 'walls', len(L['walls']), 'labels', len(L['labels']))
