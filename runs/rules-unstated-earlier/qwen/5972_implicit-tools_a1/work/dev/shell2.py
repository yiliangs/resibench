from geom import *
from shapely.geometry import box, Polygon
from shapely.ops import unary_union
from shell import FREE, INNER, CORE_U

# stair / lift rectangles in uv (w,e,s,n)
S1 = (18.493, 23.218, 7.403, 10.207)
S2 = (17.405, 22.102, 27.075, 29.860)
S3 = (16.220, 20.945, 46.765, 49.532)

P = dict(aA=15.04, b1=18.10, b2=38.10, vCn=50.35)

def territories(P):
    aA, b1, b2, vCn = P['aA'], P['b1'], P['b2'], P['vCn']
    vA0, vA1 = 7.303, 10.307
    vB0, vB1 = 26.975, 29.960
    vC0, vC1 = 46.665, 49.632
    T = {}
    T[3] = FREE.intersection(box(-10, -10, 40, vA0)).union(
        FREE.intersection(box(-10, vA0, aA, vA1)))
    T[0] = FREE.intersection(box(-10, vA1, 40, b1))
    T[5] = FREE.intersection(box(-10, b1, 40, vB0))
    T[2] = FREE.intersection(box(-10, vB1, 40, b2))
    T[1] = FREE.intersection(box(-10, b2, 40, vC0))
    T[4] = FREE.intersection(box(-10, vCn, 40, 70))
    LA = FREE.intersection(box(aA, vA0, S1[0], vA1))
    LB = FREE.intersection(box(-10, vB0, S2[0], vB1))
    LC = FREE.intersection(box(-10, vC0, S3[0], vC1)).union(
        FREE.intersection(box(-10, vC1, 40, vCn)))
    return T, (LA, LB, LC)

if __name__ == '__main__':
    T, L = territories(P)
    tgt = {p['unit_index']: p['net_area'] for p in DATA['programme']}
    tot = 0
    for i in [3, 0, 5, 2, 1, 4]:
        g = T[i].area
        tot += g
        print('unit %d  gross %7.3f  target %3d  wall-allow %6.3f  bounds %s' %
              (i, g, tgt[i], g - tgt[i], ['%.2f' % b for b in T[i].bounds]))
    print('landing gross', ['%.3f' % x.area for x in L], 'sum %.3f' % sum(x.area for x in L))
    print('total gross units %.3f + landings %.3f = %.3f (FREE %.3f)' %
          (tot, sum(x.area for x in L), tot + sum(x.area for x in L), FREE.area))
