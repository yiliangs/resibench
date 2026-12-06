import json, math
from shapely.geometry import Polygon, LineString
data = json.loads(open('input.json').read())
ALPHA=34.66; OX,OY=14.176,-14.285
def rot(pts):
    a=math.radians(ALPHA);c,s=math.cos(a),math.sin(a)
    return [[c*x-s*y+OX, s*x+c*y+OY] for x,y in pts]
P=Polygon(rot(data['outline']))
cores=[Polygon(rot(c['polygon']['exterior'] if isinstance(c['polygon'],dict) else c['polygon'])) for c in data['cores']]
print('X-slices (Y intervals of outline minus cores):')
for X in [1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31,32,33,34]:
    line=LineString([(X,-5),(X,40)])
    inter=P.intersection(line)
    segs=[]
    if inter.is_empty: continue
    geoms = inter.geoms if hasattr(inter,'geoms') else [inter]
    for g in geoms:
        ys=[p[1] for p in g.coords]; segs.append((min(ys),max(ys)))
    # subtract cores
    free=[]
    for a,b in segs:
        cuts=[]
        for cp in cores:
            ci=cp.intersection(line)
            if not ci.is_empty:
                cg=ci.geoms if hasattr(ci,'geoms') else [ci]
                for gg in cg:
                    yy=[p[1] for p in gg.coords]; cuts.append((min(yy),max(yy)))
        cuts.sort()
        cur=a
        for ca,cb in cuts:
            if ca>cur: free.append((round(cur,2),round(min(ca,b),2)))
            cur=max(cur,cb)
        if cur<b: free.append((round(cur,2),round(b,2)))
    print(X, [(round(a,2),round(b,2)) for a,b in segs], 'free', free)
