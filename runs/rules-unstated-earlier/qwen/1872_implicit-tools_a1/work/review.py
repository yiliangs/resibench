from check import *
from shapely.geometry import Point, LineString, box
import math

from plan import P

def review():
    r = evaluate(P, verbose=False)
    rooms, assigned, LB = r['rooms'], r['assigned'], labels(P)
    inner, coreU, wallU = r['inner'], r['coreU'], r['wallU']
    facade_line = inner.boundary
    print('problems:', r['problems'])
    print('--- rooms ---')
    counts = {}
    for i, rm in enumerate(rooms):
        if i not in assigned:
            print('UNLABELED', rm.area); continue
        u, v, un, ty = LB[assigned[i]]
        b = rm.bounds
        w, h = b[2] - b[0], b[3] - b[1]
        # facade contact
        fc = rm.boundary.intersection(facade_line.buffer(0.03))
        fl = fc.length if not fc.is_empty else 0.0
        # narrowness: erode until empty
        rad = 0.0
        for t in [x / 100 for x in range(10, 300, 5)]:
            if rm.buffer(-t).is_empty:
                break
            rad = t
        counts.setdefault(un, []).append(ty)
        flag = ''
        if ty in ('living', 'bedroom') and fl < 0.9:
            flag += ' NO-WINDOW!'
        if rad < 0.55 and ty not in ('corridor', 'storeroom'):
            flag += ' NARROW(%.2f)' % rad
        print('u%d %-9s %6.2f  bbox %5.2fx%5.2f  facade %5.2f  insc.r %.2f%s'
              % (un, ty, rm.area, w, h, fl, rad, flag))
    print('--- room counts ---')
    for un in sorted(counts):
        c = counts[un]
        n = c.count('living') + c.count('bedroom') + 0.5 * c.count('kitchen')
        print('unit %d: %.1f rooms (target %.1f)  %s' % (un, n, D_PROG[un]['rooms'], sorted(c)))
    print('--- doors ---')
    walls = build_walls(P)
    for (u, v, ori, w, kind) in doors(P):
        pt = Point(u, v)
        cands = [(p, t) for p, t in walls if t > 0 and wall_band(p, t).distance(pt) < 0.06]
        ok = False
        for p, t in cands:
            ls = LineString(p)
            # direction check
            seg_ok = False
            for a, b in zip(p[:-1], p[1:]):
                dx, dy = b[0] - a[0], b[1] - a[1]
                L = math.hypot(dx, dy)
                if L < 1e-9: continue
                horiz = abs(dy) < 1e-9
                if (ori == 'h') != horiz: continue
                # project door centre and ends
                if horiz:
                    lo, hi = sorted([a[0], b[0]])
                    if lo - 1e-6 <= u - w / 2 and u + w / 2 <= hi + 1e-6 and abs(v - a[1]) < t / 2 + 0.06:
                        seg_ok = True
                else:
                    lo, hi = sorted([a[1], b[1]])
                    if lo - 1e-6 <= v - w / 2 and v + w / 2 <= hi + 1e-6 and abs(u - a[0]) < t / 2 + 0.06:
                        seg_ok = True
            if seg_ok: ok = True
        th = max([t for p, t in cands] or [0.1])
        cut = box(u-w/2, v-th/2, u+w/2, v+th/2) if ori=='h' else box(u-th/2, v-w/2, u+th/2, v+w/2)
        corehit = cut.intersection(coreU).area
        msg = ''
        if not ok: msg += ' NOT-ON-WALL'
        if corehit > 1e-6: msg += ' CUTS-CORE %.3f' % corehit
        if not cands: msg += ' NO-WALL-AT-POINT'
        print('door %-8s (%5.2f,%5.2f) %s w%.2f%s' % (kind, u, v, ori, w, msg))

if __name__ == '__main__':
    review()
