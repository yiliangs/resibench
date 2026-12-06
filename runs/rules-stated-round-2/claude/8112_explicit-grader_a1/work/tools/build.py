import json, sys
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from shapely import affinity
O=[[1.73, 10.64], [1.87, 10.82], [3.65, 13.21], [5.32, 12.21], [9.42, 17.69], [9.98, 18.45], [8.53, 19.79], [10.43, 22.32], [10.58, 22.52], [12.14, 24.6], [12.48, 25.07], [12.9, 24.82], [14.1, 24.1], [14.74, 24.95], [18.83, 30.42], [18.82, 30.42], [17.34, 31.69], [19.13, 34.08], [19.2, 34.18], [20.97, 36.54], [22.62, 35.55], [22.86, 35.87], [31.7, 29.26], [31.71, 29.27], [31.97, 29.08], [29.5, 25.78], [29.25, 25.97], [29.24, 25.97], [29.14, 26.05], [28.79, 26.32], [26.25, 22.92], [24.79, 20.97], [20.83, 15.68], [20.43, 15.13], [16.01, 9.21], [15.02, 7.89], [14.58, 7.3], [12.01, 3.87], [12.73, 3.34], [12.59, 3.16], [12.6, 3.14], [10.45, 0.26], [10.44, 0.26], [10.25, 0.0], [3.64, 4.95], [1.48, 6.56], [1.47, 6.55], [1.22, 6.73], [1.42, 7.0], [0.96, 7.43], [0.0, 8.32]]
S1=[[11.09, 11.76], [15.21, 8.68], [13.87, 6.89], [9.75, 9.97]]
S2=[[25.08, 21.89], [20.93, 24.99], [22.3, 26.82], [26.45, 23.71]]
def uv(p): x,y=p; return (0.6*x+0.8*y, -0.8*x+0.6*y)
def xy(p): u,v=p; return (round(0.6*u-0.8*v,2), round(0.8*u+0.6*v,2))
OUT=Polygon([uv(p) for p in O]); C1=Polygon([uv(p) for p in S1]); C2=Polygon([uv(p) for p in S2])
FAC=0.3
from layout_uv import walls, labels, doors
def build(use_xy=False):
    out=OUT if not use_xy else Polygon(O)
    inner=out.buffer(-FAC,join_style=2)
    ws=[]
    for w in walls:
        pts=[xy(p) for p in w['path']] if use_xy else w['path']
        if w['t']>0: ws.append(LineString(pts).buffer(w['t']/2,cap_style=2,join_style=2))
    free=inner.difference(unary_union(ws)).difference(C1 if not use_xy else Polygon(S1)).difference(C2 if not use_xy else Polygon(S2))
    # zero walls split
    zs=[LineString([xy(p) for p in w['path']] if use_xy else w['path']) for w in walls if w['t']==0]
    from shapely.ops import split
    geoms=list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
    for z in zs:
        ng=[]
        for g in geoms:
            try: ng+=list(split(g,z).geoms)
            except Exception: ng.append(g)
        geoms=ng
    return geoms
if __name__=='__main__':
    geoms=build()
    tot={}; used=set()
    for l in labels:
        pt=Point(l['at'])
        hit=[i for i,g in enumerate(geoms) if g.buffer(1e-6).contains(pt)]
        if not hit: print('LABEL MISS',l); continue
        g=geoms[hit[0]]; used.add(hit[0])
        mrr=g.minimum_rotated_rectangle; 
        c=list(mrr.exterior.coords); import math
        d=sorted([math.dist(c[0],c[1]),math.dist(c[1],c[2])])
        print(f"{str(l.get('unit','-')):>2} {l['type']:10s} area {g.area:6.2f} rect {d[0]:.2f}x{d[1]:.2f} fill {g.area/mrr.area:.2f}")
        k=l.get('unit','pub'); tot[k]=tot.get(k,0)+g.area
    for k,v in sorted(tot.items(),key=str): print('TOTAL',k,round(v,2))
    un=[g.area for i,g in enumerate(geoms) if i not in used]
    print('unused',[round(a,2) for a in un if a>0.01], round(sum(un),2))
    res={"facade":FAC,"walls":[{"path":[list(xy(p)) for p in w['path']],"thickness":w['t']} for w in walls],
         "labels":[dict(l,at=list(xy(l['at']))) for l in labels],
         "doors":[dict(d,at=list(xy(d['at']))) for d in doors]}
    json.dump(res,open('/home/agent/work/layout.json','w'))
