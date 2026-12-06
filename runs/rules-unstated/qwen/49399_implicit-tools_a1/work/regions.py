from geo import *
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

# parameters (rotated frame)
P = dict(
    S1E=15.2,    # unit1 south ext east / unit2 south band west
    N1E=16.3,    # unit1 north ext east / unit2 north band west
    B23=22.0,    # unit2 / unit3+unit0 boundary
    SN0=24.5,    # unit0 north ext west bound
    TSP_S=-1.05, # spine south edge
    TSP_N=0.43,  # spine north edge
)

def regions(P):
    s1e,n1e,b23,sn0 = P['S1E'],P['N1E'],P['B23'],P['SN0']
    ts,tn = P['TSP_S'],P['TSP_N']
    R = {}
    R['spine'] = box(13.754, ts, 29.335, tn)
    R['landing2'] = unary_union([box(13.754, ts, 16.517, 1.87), box(13.754,1.87,14.75,3.06)])
    R['landing1'] = box(29.335, ts, 32.013, 1.872)
    R['unit1'] = unary_union([box(7.0,-8.0,13.754,11.5), box(13.754,-8.0,s1e,ts), box(13.754,4.419,n1e,11.5)]).intersection(RPLATE)
    R['unit2'] = unary_union([box(n1e,4.419,b23,11.5), box(17.952,tn,b23,4.419), box(s1e,-8.0,b23,ts)]).intersection(RPLATE)
    R['unit3'] = box(b23,-8.0,32.013,ts).intersection(RPLATE)
    R['unit0'] = unary_union([box(b23,tn,27.911,4.405), box(b23,4.405,sn0,11.5), box(sn0,4.405,32.013,11.5),
                              box(32.013,-8.0,38.5,11.5)]).intersection(RPLATE)
    return R

if __name__ == "__main__":
    R = regions(P)
    cores = unary_union(RCORES)
    pub = unary_union([R['spine'],R['landing2'],R['landing1']])
    tot=0
    for k in ['unit0','unit1','unit2','unit3']:
        a = R[k].difference(cores).difference(pub).area
        tot+=a
        print(k, round(a,2))
    print("units total", round(tot,2))
    print("public", round(pub.difference(cores).area,2))
    print("cores", round(cores.area,2))
    covered = unary_union([R[k] for k in R]).area
    print("uncovered plate", round(RPLATE.area-covered,2))
    # check overlaps between units
    import itertools
    for a,b in itertools.combinations(['unit0','unit1','unit2','unit3'],2):
        ov=R[a].intersection(R[b]).area
        if ov>0.01: print("OVERLAP",a,b,round(ov,3))
