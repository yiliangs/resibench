from geom import *
from shapely.geometry import box
from shapely.ops import unary_union

F = 0.30
INNER = OUT_UV.buffer(-F, join_style=2)
CORE_U = unary_union([g for t, g in CORES_UV])
FREE = INNER.difference(CORE_U)

# stair bands (uv):  west edge, v0, v1
ST = [(18.493, 7.403, 10.207), (17.405, 27.075, 29.860), (16.220, 46.765, 49.532)]

def cum(v):
    return FREE.intersection(box(-10, -10, 40, v)).area

def between(a, b):
    return FREE.intersection(box(-10, a, 40, b)).area

if __name__ == '__main__':
    print('FREE', FREE.area)
    for w, v0, v1 in ST:
        print('stair w=%.3f v %.3f..%.3f  band free %.3f' % (w, v0, v1, between(v0, v1)))
    print('south of st1 %.3f' % between(-10, ST[0][1]))
    print('north of st3 %.3f' % between(ST[2][2], 70))
    print('between st1N and st2S %.3f' % between(ST[0][2], ST[1][1]))
    print('between st2N and st3S %.3f' % between(ST[1][2], ST[2][1]))
    for v in [5, 6, 7, 16, 17, 18, 19, 20, 36, 37, 38, 39, 40, 50, 51, 52, 53]:
        print('cum(%d) = %.3f' % (v, cum(v)))
