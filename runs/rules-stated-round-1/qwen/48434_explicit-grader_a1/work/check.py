import math
from shapely.geometry import Point, LineString, Polygon, MultiPolygon
from shapely.ops import unary_union
import design as d
from geom import OUT, CORE_UNION, CORES, build, label_cells

cells, band, wu = build(d.walls, d.FACADE)
lc = label_cells(cells, d.labels)
# index cells by label
lab_cell = {}
for c,h in lc:
    if h: lab_cell[(h['type'],h.get('unit'),tuple(h['at']))]=c
# leaks: touching cells with different label
print('--- leaks (touching cells, different labels) ---')
for i in range(len(lc)):
    for j in range(i+1,len(lc)):
        c1,h1=lc[i]; c2,h2=lc[j]
        inter=c1.boundary.intersection(c2.boundary)
        if inter.length>0.05:
            k1=(h1['type'],h1.get('unit')) if h1 else None
            k2=(h2['type'],h2.get('unit')) if h2 else None
            if k1!=k2:
                print('LEAK',k1,k2,'len',round(inter.length,2))
# door -> adjacent cells
def cells_at(pt):
    res=[]
    eps=0.18
    for c,h in lc:
        if c.distance(Point(pt))<eps: res.append((c,h))
    return res
print('--- door connectivity ---')
parent=list(range(len(lc)))
def find(x):
    while parent[x]!=x: parent[x]=parent[parent[x]]; x=parent[x]
    return x
def union(a,b): parent[find(a)]=find(b)
class G:
    def add_node(self,i): pass
    def add_edge(self,a,b): union(a,b)
    def subgraph(self,nodes):
        groups={}
        for n in nodes: groups.setdefault(find(n),[]).append(n)
        class S: pass
        s=S(); s.comps=list(groups.values()); return s
G=G()
for idx,(c,h) in enumerate(lc):
    if h: G.add_node(idx)
for dr in d.doors:
    near=cells_at(dr['at'])
    ids=[i for i,(c,h) in enumerate(lc) if any(c is cc for cc,_ in near) and h]
    # map
    ids=[]
    for i,(c,h) in enumerate(lc):
        if h and c.distance(Point(dr['at']))<0.2: ids.append(i)
    if len(ids)<2:
        print('DOOR not between 2 rooms:',dr['at'],dr['kind'],'n=',len(ids))
    for a in ids:
        for b in ids:
            if a!=b: G.add_edge(a,b)
# unit connectivity
for u in range(4):
    nodes=[i for i,(c,h) in enumerate(lc) if h and h.get('unit')==u]
    sub=G.subgraph(nodes)
    comps=sub.comps
    print('unit',u,'rooms',len(nodes),'components',len(comps))
# entrance connects to public/stair
pub=[i for i,(c,h) in enumerate(lc) if h and h['type']=='corridor' and h.get('unit') is None]
for dr in d.doors:
    if dr['kind']=='entrance':
        ids=[i for i,(c,h) in enumerate(lc) if h and c.distance(Point(dr['at']))<0.2]
        print('entrance',dr['at'],'links',[(lc[i][1]['type'],lc[i][1].get('unit')) for i in ids])
# facade lengths for bedrooms/living
print('--- facade / glazing ---')
inner=OUT.buffer(-d.FACADE, join_style=2)
facade_line=OUT.boundary
for (t,u,at),c in lab_cell.items():
    if t in ('bedroom','living'):
        # facade contact: cell boundary near outline
        fb=c.boundary.intersection(OUT.boundary.buffer(d.FACADE+0.02))
        # length of cell edges lying on outline
        Lfac=0
        for seg in (fb.geoms if hasattr(fb,'geoms') else [fb]):
            if seg.length>0.05: Lfac+=seg.length
        # better: distance to outline
        onfac=c.boundary.intersection(OUT.boundary.buffer(d.FACADE+0.05))
        Lf=onfac.length
        need=c.area/10/1.4
        mr=c.minimum_rotated_rectangle
        xs,ys=mr.exterior.coords.xy
        import math as m
        e=[m.hypot(xs[i+1]-xs[i],ys[i+1]-ys[i]) for i in range(4)]
        short,long_=min(e),max(e)
        print(f'u{u} {t} area={c.area:.1f} facade={Lf:.2f} need={need:.2f} ok={Lf>=need} ratio={short/long_:.2f}')
print('--- kitchen proportions ---')
for (t,u,at),c in lab_cell.items():
    if t=='kitchen':
        mr=c.minimum_rotated_rectangle; xs,ys=mr.exterior.coords.xy
        import math as m
        e=[m.hypot(xs[i+1]-xs[i],ys[i+1]-ys[i]) for i in range(4)]
        print(f'u{u} kitchen area={c.area:.1f} fill={c.area/mr.area:.2f} ratio={min(e)/max(e):.2f}')
