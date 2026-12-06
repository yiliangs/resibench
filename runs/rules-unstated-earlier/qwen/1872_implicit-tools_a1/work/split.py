from frame import *
from shapely.geometry import box
from shapely.ops import unary_union

inner = OUTL.buffer(-0.3, join_style=2)
coreU = unary_union([l for t, g, l in CORES])
usable = inner.difference(coreU)

def regions(b1, vB, b2, vC):
    R = {}
    R[0] = usable.intersection(box(-1, -1, 5.97, 20))
    R[1] = usable.intersection(box(5.97, -1, b1, 8.14).union(box(8.52, 8.14, b1, 20)))
    R[2] = usable.intersection(box(b1, -1, 19.91, 20).union(box(19.91, -1, 22.42, vB)))
    R[3] = usable.intersection(box(22.42, -1, b2, 20).union(box(19.91, vB, 22.42, 6.95)))
    R[4] = usable.intersection(box(b2, -1, 33.78, 20).union(box(33.78, -1, 36.39, vC)))
    R[5] = usable.intersection(box(36.39, -1, 45, 20).union(box(33.78, vC, 36.39, 8.12)))
    return R

if __name__ == '__main__':
    import sys
    b1, vB, b2, vC = [float(x) for x in sys.argv[1:5]] if len(sys.argv) > 4 else (14.0, 3.6, 28.2, 4.6)
    R = regions(b1, vB, b2, vC)
    tot = 0
    for k, r in R.items():
        print(k, '%.2f' % r.area, 'target', D['programme'][k]['net_area'],
              'delta %.2f' % (r.area - D['programme'][k]['net_area']))
        tot += r.area
    print('sum %.2f  usable %.2f  unassigned %.2f' % (tot, usable.area, usable.area - tot))
