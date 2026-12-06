from geo import *
from shapely.geometry import Polygon, box
from shapely.ops import unary_union

P = dict(B2=21.9, U3N=3.6, S1E=16.5, N1E=16.3, L1E=32.94,
         U2NW=16.3, U2SW=16.5)

def regions(P):
    b2,u3n,s1e,n1e,l1e = P['B2'],P['U3N'],P['S1E'],P['N1E'],P['L1E']
    u2nw,u2sw=P['U2NW'],P['U2SW']
    R={}
    R['land2']=unary_union([box(13.754,-1.05,17.952,0.43), box(13.754,0.43,16.517,1.87), box(13.754,1.87,14.75,3.06)])
    R['land1']=unary_union([box(27.911,-1.05,32.013,0.393), box(29.335,0.393,32.013,1.872), box(32.013,-1.05,l1e,4.405)])
    R['unit1']=unary_union([box(7.0,-8,13.754,11.5), box(13.754,-8,s1e,-1.05), box(13.754,4.419,n1e,11.5)]).intersection(RPLATE)
    R['unit2']=unary_union([box(17.952,-8,b2,11.5), box(u2nw,4.419,17.952,11.5), box(u2sw,-8,17.952,-1.05)]).intersection(RPLATE)
    R['unit3']=box(b2,-8,27.911,u3n).intersection(RPLATE)
    R['unit0']=unary_union([box(32.013,-8,38.5,-1.05), box(l1e,-1.05,38.5,4.405), box(32.013,4.405,38.5,11.5),
                            box(b2,u3n,27.911,11.5), box(27.911,4.405,32.013,11.5), box(27.911,-8,32.013,-1.05)]).intersection(RPLATE)
    R['log1']=box(7.85,-2.51,9.4,1.65).intersection(RPLATE)
    R['log0ne']=box(34.6,7.549,37.944,10.849).intersection(RPLATE)
    R['log0se']=box(33.7,-5.71,36.3,-4.3).intersection(RPLATE)
    R['log0n']=box(21.9,7.8,24.0,9.66).intersection(RPLATE)
    R['unit1']=R['unit1'].difference(R['log1'])
    R['unit0']=R['unit0'].difference(unary_union([R['log0ne'],R['log0se'],R['log0n']]))
    return R

if __name__=="__main__":
    R=regions(P); cores=unary_union(RCORES)
    pub=unary_union([R['land2'],R['land1']])
    logs=unary_union([R['log1'],R['log0ne'],R['log0se'],R['log0n']])
    tot=0
    for k in ['unit0','unit1','unit2','unit3']:
        a=R[k].difference(cores).difference(pub).area; tot+=a
        print(k,round(a,2))
    print("units gross",round(tot,2),"public",round(pub.difference(cores).area,2),"loggias",round(logs.area,2))
    unc=RPLATE.difference(unary_union(list(R.values())+[cores]))
    print("uncovered",round(unc.area,2))
    for g in (unc.geoms if hasattr(unc,'geoms') else [unc]):
        if g.area>0.1: print("  UNC",round(g.area,2),tuple(round(v,2) for v in g.bounds))
    import itertools
    for a,b in itertools.combinations(['unit0','unit1','unit2','unit3'],2):
        ov=R[a].intersection(R[b]).area
        if ov>0.05: print("OV",a,b,round(ov,2))
    for k in ['unit0','unit1','unit2','unit3']:
        ov=R[k].intersection(pub).area
        if ov>0.05: print("OVpub",k,round(ov,2))
