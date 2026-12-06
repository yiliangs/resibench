import json
from shapely.geometry import Polygon, Point, LineString, MultiPolygon
from shapely.ops import unary_union

D = json.load(open('/home/agent/work/input.json'))
L = json.load(open('/home/agent/work/layout.json'))
outline = Polygon(D['outline'])
cores = []
for c in D['cores']:
    p = c['polygon']
    if isinstance(p, dict):
        cores.append(Polygon(p['exterior'], p['holes']))
    else:
        cores.append(Polygon(p))
FAC = L['facade']

def free_space(cut):
    bands = []
    for w in L['walls']:
        if w['thickness'] <= 0:
            continue
        bands.append(LineString(w['path']).buffer(w['thickness']/2, cap_style=2, join_style=2))
    solid = unary_union(bands)
    if cut:
        cuts = []
        for d in L['doors']:
            ax, ay = d['at']
            # find wall direction: nearest wall segment
            best = None; bd = 1e9
            for w in L['walls']:
                if w['thickness'] <= 0:
                    continue
                ls = LineString(w['path'])
                dd = ls.distance(Point(ax, ay))
                if dd < bd:
                    bd = dd; best = w
            ls = LineString(best['path'])
            # direction at nearest point
            np = ls.interpolate(ls.project(Point(ax, ay)))
            eps = 0.01
            p1 = ls.interpolate(max(0, ls.project(Point(ax, ay))-eps))
            p2 = ls.interpolate(min(ls.length, ls.project(Point(ax, ay))+eps))
            dx, dy = p2.x-p1.x, p2.y-p1.y
            n = (-dy, dx); nl = (n[0]**2+n[1]**2)**0.5 or 1
            n = (n[0]/nl, n[1]/nl); dl = (dx**2+dy**2)**0.5 or 1
            dirv = (dx/dl, dy/dl)
            wdt = d['width']; hx, hy = dirv[0]*wdt/2, dirv[1]*wdt/2
            nx, ny = n[0]*0.5, n[1]*0.5
            cuts.append(Polygon([(ax-hx-nx, ay-hy-ny), (ax+hx-nx, ay+hy-ny),
                                 (ax+hx+nx, ay+hy+ny), (ax-hx+nx, ay-hy+ny)]))
        solid = solid.difference(unary_union(cuts))
    fr = outline.buffer(-FAC, join_style=2).difference(solid)
    ps = list(fr.geoms) if isinstance(fr, MultiPolygon) else [fr]
    return [p for p in ps if p.area > 0.05]

polys = free_space(False)
cpolys = free_space(True)
def find(ps, pt):
    P = Point(pt)
    for p in ps:
        if p.covers(P):
            return p
    return None
pinfo = {}
for lab in L['labels']:
    p = find(polys, lab['at'])
    if p is None:
        print('MISS', lab); continue
    if id(p) not in pinfo:
        pinfo[id(p)] = (lab['type'], lab.get('unit'), p)
ua = {}
for pid, (t, u, p) in pinfo.items():
    if u is not None and t != 'balcony':
        ua.setdefault(u, {})[pid] = p.area
print('=== unit net areas (rounded JSON) ===')
for u in sorted(ua):
    a = sum(ua[u].values()); tgt = D['programme'][u]['net_area']
    print('unit', u, round(a, 2), 'tgt', tgt, 'd', round(a-tgt, 2))
comp_of = {}
for i, cp in enumerate(cpolys):
    for pid, (t, u, p) in pinfo.items():
        if cp.covers(p.representative_point()):
            comp_of[pid] = i
cor_comps = set(comp_of[pid] for pid, (t, u, p) in pinfo.items() if t == 'corridor' and u is None)
uc = {}
for pid, (t, u, p) in pinfo.items():
    if u is not None and t != 'balcony':
        uc.setdefault(u, set()).add(comp_of.get(pid))
for u in sorted(uc):
    print('unit', u, 'connected', len(uc[u]) == 1 and None not in uc[u])
for t, g in zip([c['type'] for c in D['cores']], cores):
    if t == 'staircase':
        cc = None
        for i, cp in enumerate(cpolys):
            if cp.covers(g.representative_point()):
                cc = i
        print('stair reachable', cc in cor_comps)
# facade contact
fb = outline.difference(outline.buffer(-FAC, join_style=2))
for pid, (t, u, p) in pinfo.items():
    if t in ('living', 'bedroom', 'kitchen') and p.distance(fb) > 0.03:
        print('NO FACADE', t, u)
print('labels', len(L['labels']), 'doors', len(L['doors']))
# door on wall + min rooms
solid0 = unary_union([LineString(w['path']).buffer(w['thickness']/2, cap_style=2, join_style=2) for w in L['walls'] if w['thickness'] > 0])
for d in L['doors']:
    if not solid0.covers(Point(d['at'])):
        print('DOOR OFF WALL', d)
for pid, (t, u, p) in pinfo.items():
    if t == 'bedroom' and p.area < 9.5:
        print('SMALL BEDROOM', u, round(p.area, 2))
    if t == 'living' and p.area < 12:
        print('SMALL LIVING', u, round(p.area, 2))
    if t == 'bathroom' and p.area < 3.0:
        print('SMALL BATH', u, round(p.area, 2))
# zero-wall demising check: both sides same unit
for w in L['walls']:
    if w['thickness'] == 0:
        ls = LineString(w['path']); mp = ls.interpolate(0.5, normalized=True)
        # sample perpendicular
        p1 = ls.interpolate(0.49, normalized=True); p2 = ls.interpolate(0.51, normalized=True)
        dx, dy = p2.x-p1.x, p2.y-p1.y; nl = (dx*dx+dy*dy)**0.5 or 1
        n = (-dy/nl*0.2, dx/nl*0.2)
        a = find(polys, (mp.x+n[0], mp.y+n[1])); b2 = find(polys, (mp.x-n[0], mp.y-n[1]))
        ua1 = pinfo.get(id(a), (None, None))[1] if a is not None else None
        ua2 = pinfo.get(id(b2), (None, None))[1] if b2 is not None else None
        if ua1 != ua2:
            print('ZERO WALL CROSS UNIT', ua1, ua2)
print('checks done')
