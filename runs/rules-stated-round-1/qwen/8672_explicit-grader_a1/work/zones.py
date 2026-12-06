from geo import *
from shapely.geometry import Polygon as P

def rect(s0,s1,t0,t1):
    return P([xy(s0,t0),xy(s1,t0),xy(s1,t1),xy(s0,t1)])

TB=10.30; TT=18.17
# left region approx via outline clip
def left_region(smax):
    r = rect(-2.0, smax, 10.0, 23.0)
    return r.intersection(OUT)

def right_region(smin):
    r = rect(smin, 58.0, 10.0, 23.0)
    return r.intersection(OUT)

cores = []
for core in INPUT['cores']:
    pts = core['polygon']
    if isinstance(pts, dict): pts = pts['exterior']
    cores.append(P(pts))
CORES = unary_union(cores)

def net_estimate(region):
    # subtract facade band and cores; rough internal wall allowance
    facade = OUT.boundary.buffer(0.30, cap_style=2)
    r = region.difference(CORES)
    gross = r.area
    fac = r.intersection(facade).area
    return gross, fac

for S01 in [19.0,19.5,20.0]:
    u0 = rect(9.42,11.97,TB,14.76).union(rect(11.97,S01,TB,TT))
    u1 = rect(S01,25.85,TB,TT).union(rect(25.85,28.40,TB,14.79))
    print('S01',S01,'u0 gross',round(u0.area,1),'u1 gross',round(u1.area,1))
for S34 in [36.5,37.0,37.5]:
    u3 = rect(28.40,30.05,TB,14.79).union(rect(30.05,S34,TB,TT))
    u4 = rect(S34,43.91,TB,TT).union(rect(43.91,46.50,TB,14.75))
    print('S34',S34,'u3 gross',round(u3.area,1),'u4 gross',round(u4.area,1))
u2 = left_region(7.79).union(rect(7.79,9.42,TB,14.76)).union(rect(8.28,9.42,14.76,16.46))
u5 = right_region(48.15).union(rect(46.50,48.15,TB,14.75))
print('u2 gross',round(u2.difference(CORES).area,1),'u5 gross',round(u5.difference(CORES).area,1))
print('u2 facade', round(net_estimate(u2)[1],1), 'u5 facade', round(net_estimate(u5)[1],1))
