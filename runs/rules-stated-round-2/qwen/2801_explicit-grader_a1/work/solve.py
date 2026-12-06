from data import *
from shapely.geometry import box
from shapely.ops import unary_union
core_union = unary_union([p for t,p in cores])

def make(facade):
    interior = loc_outline.buffer(-facade, join_style=2).difference(core_union)
    def A(v):
        return box(-2,2.0,16,v).intersection(interior).area
    return interior, A

for facade in [0.3,0.35,0.4]:
    interior,A = make(facade)
    total=A(46.4)
    print(f"facade {facade}: available {total:.1f} per unit {total/4:.1f}")
    cuts=[2.2]
    for k in [1,2,3]:
        lo,hi=2.2,46.4
        for _ in range(50):
            mid=(lo+hi)/2
            if A(mid)<k*total/4: lo=mid
            else: hi=mid
        cuts.append((lo+hi)/2)
    cuts.append(46.4)
    print("  cuts:",[round(c,2) for c in cuts])
    for i in range(4):
        print(f"   unit{i} V{cuts[i]:.2f}-{cuts[i+1]:.2f} int {A(cuts[i+1])-A(cuts[i]):.1f}")
