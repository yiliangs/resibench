import json, math
from shapely.geometry import Point, LineString
from shapely.ops import unary_union
import floor, frame

lay = json.load(open('/home/agent/work/layout.json'))
fs, assigned, ua, probs = floor.evaluate(lay, verbose=False)
inner = floor.usable(lay['facade'])
bands = [floor.wall_band(w) for w in lay['walls'] if w['thickness'] > 0]

print('== areas ==')
for pr in floor.INP['programme']:
    u = pr['unit_index']
    print('unit %d  %.2f / %.1f  (%+.1f%%)' % (u, ua[u], pr['net_area'], 100 * (ua[u] - pr['net_area']) / pr['net_area']))

print('== room counts (Swiss convention) ==')
for pr in floor.INP['programme']:
    u = pr['unit_index']
    rs = [l['type'] for i, l in assigned.items() if l.get('unit') == u]
    n = rs.count('bedroom') + rs.count('living') + 0.5 * rs.count('kitchen')
    print('unit %d  %.1f rooms (target %.1f)  %s' % (u, n, pr['rooms'], sorted(rs)))

print('== daylight: habitable rooms touching facade ==')
fb = inner.boundary
for i, l in sorted(assigned.items(), key=lambda kv: (kv[1].get('unit', -1), kv[1]['type'])):
    if l['type'] not in ('living', 'bedroom', 'kitchen'):
        continue
    shared = fs[i].boundary.intersection(fb)
    print('unit %s %-8s %6.2f m2  facade frontage %.2f m' % (l.get('unit'), l['type'], fs[i].area, shared.length))

print('== small rooms ==')
for i, l in assigned.items():
    if fs[i].area < 3.0:
        print('unit %s %-9s %.2f m2' % (l.get('unit'), l['type'], fs[i].area))

print('== door openings ==')
bad = 0
for d in lay['doors']:
    p = Point(d['at'])
    cands = [(LineString(w['path']).distance(p), w) for w in lay['walls']
             if LineString(w['path']).distance(p) <= max(w['thickness'] / 2, 0.02) + 1e-6]
    if not cands:
        print('NO WALL', d); bad += 1; continue
    cands.sort(key=lambda c: c[0])
    w = cands[0][1]
    ls = LineString(w['path'])
    s = ls.project(p)
    a = ls.interpolate(max(0, s - 0.01)); b = ls.interpolate(min(ls.length, s + 0.01))
    tx, ty = b.x - a.x, b.y - a.y
    n = math.hypot(tx, ty); tx, ty = tx / n, ty / n
    nx, ny = -ty, tx
    off = max(w['thickness'] / 2, 0) + 0.06
    sides = []
    ok = True
    for k in (-0.5, -0.25, 0, 0.25, 0.5):
        q = Point(d['at'][0] + tx * k * d['width'], d['at'][1] + ty * k * d['width'])
        if ls.distance(q) > max(w['thickness'] / 2, 0.02) + 1e-6:
            ok = False
        pair = []
        for sgn in (1, -1):
            qq = Point(q.x + sgn * nx * off, q.y + sgn * ny * off)
            hit = None
            for i, f in enumerate(fs):
                if f.contains(qq):
                    hit = ('face', i); break
            if hit is None:
                for ci, c in enumerate(floor.CORES):
                    if c.contains(qq):
                        hit = ('core', ci); break
            pair.append(hit)
        sides.append(tuple(pair))
    consistent = len(set(sides)) == 1 and None not in sides[0]
    # clearance from wall ends
    endclear = min(s, ls.length - s) - d['width'] / 2
    if not ok or not consistent:
        print('BAD OPENING', d, 'onwall', ok, 'consistent', consistent, sides[0], sides[-1]); bad += 1
    if endclear < 0.0:
        print('DOOR OVER WALL END', d, 'clearance %.2f' % endclear); bad += 1
print('door problems:', bad)

print('== corridor widths (min dimension of public corridors) ==')
for i, l in assigned.items():
    if l.get('unit') is None and l['type'] == 'corridor':
        f = fs[i]
        print('public corridor %.2f m2  bounds %s' % (f.area, [round(x, 2) for x in f.bounds]))

print('== labels clear of walls ==')
for l in lay['labels']:
    q = Point(l['at'])
    if any(b.contains(q) for b in bands) or not inner.contains(q):
        print('LABEL IN WALL', l)
print('done')
