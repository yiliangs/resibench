from geom import *
from shapely.ops import unary_union

FAC = OUTLINE.difference(OUTLINE.buffer(-0.3))
COREU = unary_union(CORES)
FREE = OUTLINE.difference(FAC).difference(COREU)

def rect(s1,s2,t1,t2):
    return frame_poly([(s1,t1),(s2,t1),(s2,t2),(s1,t2)])

def area_region(poly):
    return poly.intersection(FREE).area

def report(name, poly):
    print(f'{name:12s} gross_free={area_region(poly):7.2f}')

if __name__=='__main__':
    a0=8.6; m=20.9; a1=33.2; ct=11.0
    # unit0: s< a0 full width + finger a0..11.05 t>7.78
    u0 = rect(-1,a0,-1,15).union(rect(a0,11.05,7.78,15))
    u2 = rect(a0,13.65,-1,7.78).union(rect(13.65,m,-1,ct))
    u3 = rect(m,28.15,-1,ct).union(rect(28.15,a1,-1,7.78))
    u1 = rect(a1,43,-1,15).union(rect(30.74,a1,7.78,15))
    corr = rect(13.65,28.15,ct,15)
    report('unit0',u0); report('unit2',u2); report('unit3',u3); report('unit1',u1); report('corridor',corr)
    tot = area_region(u0)+area_region(u2)+area_region(u3)+area_region(u1)+area_region(corr)
    print('sum regions', round(tot,2), 'free', round(FREE.area,2), 'leftover', round(FREE.area-tot,2))
