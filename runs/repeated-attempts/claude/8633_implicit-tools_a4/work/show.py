from geo import *
print(math.degrees(ang))
for p in D['outline']: print([round(v,2) for v in R(p)])
for co in D['cores']:
    pts=[R(p) for p in co['polygon']]
    xs=[p[0] for p in pts]; ys=[p[1] for p in pts]
    print(co['type'], round(min(xs),2),round(max(xs),2),round(min(ys),2),round(max(ys),2))
