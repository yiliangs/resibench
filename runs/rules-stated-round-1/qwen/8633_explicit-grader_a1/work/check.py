import json, math, sys
import numpy as np
from shapely.geometry import Polygon, LineString, Point, box, MultiPolygon
from shapely.ops import unary_union, polygonize
from shapely import affinity

DATA = json.load(open('input.json'))
OUT = Polygon(DATA['outline'])
COREPolys = []
for c in DATA['cores']:
    p = c['polygon']
    if isinstance(p, dict):
        COREPolys.append(Polygon(p['exterior'], p.get('holes', [])))
    else:
        COREPolys.append(Polygon(p))
CORES = unary_union(COREPolys)

lay = json.load(open('layout.json'))
F = lay['facade']
INSET = OUT.buffer(-F, join_style=2)
FACADE_BAND = OUT.difference(INSET)

bands = []
zero = []
winfo = []
for w in lay['walls']:
    ls = LineString(w['path'])
    t = w['thickness']
    winfo.append((ls, t))
    if t > 0:
        bands.append(ls.buffer(t/2.0, cap_style=2, join_style=2))
    else:
        zero.append(ls)
WALLBAND = unary_union(bands) if bands else Polygon()

def split_free(free, lines):
    if not lines:
        return [g for g in (free.geoms if free.geom_type.startswith('Multi') else [free]) if g.area > 1e-9]
    ml = unary_union([free.boundary] + lines)
    polys = [p for p in polygonize(ml) if free.contains(p.representative_point())]
    return polys

free = INSET.difference(CORES).difference(WALLBAND)
spaces = split_free(free, zero)

# door openings
openings = []
for d in lay['doors']:
    p = Point(d['at'])
    best = None
    for ls, t in winfo:
        dist = ls.distance(p)
        if dist < 0.06 and (best is None or dist < best[0]):
            best = (dist, ls, t)
    if best is None:
        print('DOOR NOT ON WALL', d)
        continue
    dist, ls, t = best
    # local direction
    dd = ls.project(p)
    a = ls.interpolate(max(0, dd-0.05)); b = ls.interpolate(min(ls.length, dd+0.05))
    ang = math.atan2(b.y-a.y, b.x-a.x)
    th = max(t, 0.02) + 0.04
    rect = box(-d['width']/2, -th/2, d['width']/2, th/2)
    rect = affinity.rotate(rect, math.degrees(ang), origin=(0,0))
    rect = affinity.translate(rect, d['at'][0], d['at'][1])
    openings.append(rect)
    d['_rect'] = rect

free_conn = INSET.difference(CORES).difference(WALLBAND.difference(unary_union(openings)) if openings else WALLBAND)
comps = [g for g in (free_conn.geoms if free_conn.geom_type.startswith('Multi') else [free_conn])]

def comp_id(poly):
    rp = poly.representative_point()
    for i, c in enumerate(comps):
        if c.contains(rp): return i
    return -1

rows = []
for sp in spaces:
    rp = sp.representative_point()
    lab = None
    for l in lay['labels']:
        if sp.contains(Point(l['at'])):
            lab = l; break
    rows.append({'poly': sp, 'area': sp.area, 'label': lab, 'comp': comp_id(sp)})

unlabeled = sum(r['area'] for r in rows if r['label'] is None)
print('spaces:', len(rows), ' unlabeled area: %.2f' % unlabeled)
for r in sorted(rows, key=lambda r: -r['area']):
    if r['label'] is None and r['area'] > 0.15:
        print('   UNUSED %.2f at %s' % (r['area'], [round(v,2) for v in r['poly'].representative_point().coords[0]]))

covered = unary_union([r['poly'] for r in rows if r['label'] is not None] + [WALLBAND, FACADE_BAND, CORES] + openings)
print('coverage %.2f%%' % (100*OUT.intersection(covered).area/OUT.area))

# per unit
prog = {p['unit_index']: p for p in DATA['programme']}
units = {}
for r in rows:
    l = r['label']
    if l is None or 'unit' not in l: continue
    units.setdefault(l['unit'], []).append(r)
print('\n--- units ---')
for u in sorted(units):
    rs = units[u]
    net = sum(r['area'] for r in rs if r['label']['type'] != 'balcony')
    cnt = sum(1 if r['label']['type'] in ('living','bedroom') else 0.5 if r['label']['type']=='kitchen' else 0 for r in rs)
    tgt = prog[u]
    ok = abs(net-tgt['net_area']) <= 0.1*tgt['net_area']
    print('unit %d: rooms %.1f (target %.1f)  net %.1f (target %d, %+.1f%%) %s' %
          (u, cnt, tgt['rooms'], net, tgt['net_area'], 100*(net/tgt['net_area']-1), 'OK' if ok and cnt==tgt['rooms'] else 'FAIL'))
    for r in sorted(rs, key=lambda r: r['label']['type']):
        print('    %-10s %6.2f  comp %d' % (r['label']['type'], r['area'], r['comp']))
    comps_u = set(r['comp'] for r in rs)
    if len(comps_u) != 1: print('    !! NOT CONNECTED', comps_u)

corr = [r for r in rows if r['label'] and r['label']['type']=='corridor' and 'unit' not in r['label']]
ca = sum(r['area'] for r in corr)
print('\npublic corridor area %.2f = %.2f%% of plate' % (ca, 100*ca/OUT.area))

# entrance doors
print('\n--- doors ---')
for d in lay['doors']:
    if '_rect' not in d: continue
    touch = [r for r in rows if r['poly'].distance(d['_rect']) < 0.02 and r['poly'].intersection(d['_rect'].buffer(0.001)).area > 1e-6]
    tags = [(r['label']['type'] if r['label'] else 'UNUSED', r['label'].get('unit') if r['label'] else None) for r in touch]
    print(d['kind'], d['at'], d['width'], tags)
