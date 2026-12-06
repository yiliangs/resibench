import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from geom import *
from check import wall_poly, build_free, analyse

lay = json.load(open('/home/agent/work/layout.json'))
f = lay['facade']
band = OUT.difference(OUT.buffer(-f, join_style=2))
ws = [wall_poly(w['path'], w['thickness']) for w in lay['walls'] if w['thickness'] > 0]

print('--- walls outside outline ---')
for i, w in enumerate(lay['walls']):
    if w['thickness'] <= 0:
        continue
    p = wall_poly(w['path'], w['thickness'])
    d = p.difference(OUT)
    if d.area > 1e-4:
        print('  wall', i, 'outside area', round(d.area, 4))

print('--- wall / core overlap ---')
tot = 0
for i, w in enumerate(lay['walls']):
    if w['thickness'] <= 0:
        continue
    p = wall_poly(w['path'], w['thickness'])
    for j, co in enumerate(CORES):
        a = p.intersection(co).area
        if a > 1e-4:
            print('  wall', i, 'core', j, D['cores'][j]['type'], round(a, 4))
            tot += a
print('  total core overlap', round(tot, 4), 'of core area', round(sum(c.area for c in CORES), 2))

print('--- facade band / core overlap ---')
for j, co in enumerate(CORES):
    a = band.intersection(co).area
    if a > 1e-4:
        print('  band core', j, round(a, 4))

rooms, assigned, tot, probs, unlab = analyse(lay, verbose=False)
print('--- room size / daylight ---')
facade_rooms = []
for i, lb in assigned.items():
    r = rooms[i]
    ty = lb['type']
    if ty == 'balcony':
        continue
    # daylight: touches facade band, or touches a balcony of same unit
    touch_fac = r.buffer(0.25).intersects(band)
    balc = [rooms[j] for j, l2 in assigned.items()
            if l2['type'] == 'balcony' and l2.get('unit') == lb.get('unit')]
    touch_bal = any(r.buffer(0.25).intersects(b) for b in balc)
    if ty in ('living', 'bedroom', 'kitchen', 'dining'):
        if not (touch_fac or touch_bal):
            print('  NO DAYLIGHT', lb, round(r.area, 2))
    if ty == 'bedroom' and r.area < 10:
        print('  small bedroom', lb, round(r.area, 2))
    if ty == 'living' and r.area < 14:
        print('  small living', lb, round(r.area, 2))

print('--- balcony access ---')
for i, lb in assigned.items():
    if lb['type'] != 'balcony':
        continue
    r = rooms[i]
    # a balcony must touch a room of its own unit (door checked separately)
    own = [rooms[j] for j, l2 in assigned.items()
           if l2.get('unit') == lb.get('unit') and l2['type'] != 'balcony']
    if not any(r.buffer(0.25).intersects(o) for o in own):
        print('  isolated balcony', lb)

print('--- robustness: different buffer styles ---')
import check
for js in (1, 2, 3):
    for cs in (1, 2):
        orig = check.wall_poly
        check.wall_poly = lambda path, t, cs=cs, js=js: (None if t <= 0 else LineString(path).buffer(t/2.0, cap_style=cs, join_style=js))
        try:
            rr, aa, tt, pp, uu = check.analyse(lay, verbose=False)
            print('  join', js, 'cap', cs, 'rooms', len(rr), 'problems', len(pp), 'unlabelled', [(x[1], x[2]) for x in uu][:6])
        except Exception as e:
            print('  join', js, 'cap', cs, 'ERR', e)
        check.wall_poly = orig
