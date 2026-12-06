import json, math
from shapely.geometry import Polygon, LineString, box, MultiPolygon
from shapely.ops import unary_union
import shapely
from plan import OUT, COREU, CORES, w, f, polyA, clip, area, halfNE, halfSW, WREG, MREG, EREG

FAC = 0.25
# spine corridor along B at u+v = K, width WW
K = 24.0
WW = 1.5
dh = WW/2*math.sqrt(2)  # half width in (u+v) units
SPINE_LO = K - dh
SPINE_HI = K + dh

def band_uv(lo, hi, u0, u1):
    # region lo<=u+v<=hi, u0<=u<=u1  (frame A)
    return polyA([(u0, lo-u0), (u1, lo-u1), (u1, hi-u1), (u0, hi-u0)])

def report():
    spine = band_uv(SPINE_LO, SPINE_HI, 12.4, 40.5)
    print('spine gross', round(area(spine),1))
    # west NE band between spine hi and stair SW edge 26.97, v<9.1
    wne = band_uv(SPINE_HI, 26.97, 19.3, 26.6).intersection(polyA([(19.3,-30),(26.6,-30),(26.6,9.1),(19.3,9.1)]))
    print('west NE band gross', round(area(wne),1))
    print('W SW gross', round(area(WREG.intersection(halfSW(SPINE_LO))),1))
    print('M NE gross', round(area(MREG.intersection(halfNE(SPINE_HI))),1))
    print('M SW gross', round(area(MREG.intersection(halfSW(SPINE_LO))),1))
    print('E gross', round(area(EREG),1))
    print('north block v>=10.5', round(area(WREG.intersection(polyA([(12,10.5),(27,10.5),(27,25),(12,25)]))),1))

if __name__ == '__main__':
    report()
