import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, split
from design import outline, core, to_st, to_xy

FAC = 0.3
W = []
def wall(pts, th): W.append((pts, th))

# core wrap (overlap core ~0.03 to seal slivers)
wall([(8.45,6.72),(12.63,6.72)], 0.12)                 # stair west face (continuous)
wall([(8.51,6.80),(10.5825,8.90)], 0.12)               # south diagonal (s-t~1.70)
wall([(10.5825,8.90),(12.63,6.85)], 0.12)              # north diagonal (s+t~19.48)
# corridor
wall([(8.51,5.30),(12.63,5.30)], 0.12)
wall([(12.63,5.30),(12.63,6.87)], 0.15)
# unit split
wall([(8.51,4.5),(8.51,11.35)], 0.15)
wall([(9.5,0.15),(9.5,5.30)], 0.15)
# UNIT 0
wall([(0.0,4.5),(8.51,4.5)], 0.12)
wall([(2.84,0.0),(2.84,4.5)], 0.12)
wall([(5.67,0.0),(5.67,4.5)], 0.12)
wall([(0.4,5.7),(8.51,5.7)], 0.12)
wall([(4.3,5.7),(4.3,8.7)], 0.12)
wall([(4.3,8.7),(4.3,11.5)], 0.0)
wall([(6.7,5.7),(6.7,8.7)], 0.12)
wall([(4.3,8.7),(8.51,8.7)], 0.12)
wall([(0.4,4.5),(0.4,11.5)], 0.12)                     # loggia0 east boundary
# UNIT 1
wall([(12.63,0.15),(12.63,5.30)], 0.12)
wall([(12.63,4.5),(21.15,4.5)], 0.12)
wall([(16.0,0.0),(16.0,4.5)], 0.12)
wall([(19.0,0.0),(19.0,4.5)], 0.12)
wall([(20.2,0.0),(20.2,4.5)], 0.12)                    # bath1/store1 (both reach hall)
wall([(12.63,5.5),(21.15,5.5)], 0.12)
wall([(18.0,5.5),(18.0,11.5)], 0.12)                   # living1/loggia1
wall([(12.63,6.87),(12.63,11.5)], 0.0)                 # kitchen1/dining1 open

L = [
 (1.6,8.5,'living',0),(6.4,10.1,'kitchen',0),(5.5,7.2,'bathroom',0),
 (7.6,7.2,'storeroom',0),(4.0,5.1,'corridor',0),(1.4,2.2,'bedroom',0),
 (4.2,2.2,'bedroom',0),(7.3,2.2,'bedroom',0),(-1.0,8.0,'balcony',0),
 (10.6,6.0,'corridor',None),
 (11.0,2.6,'bedroom',1),(14.3,2.2,'bedroom',1),(17.5,2.2,'bedroom',1),
 (19.6,2.2,'bathroom',1),(20.7,2.2,'storeroom',1),(16.0,5.0,'corridor',1),
 (10.57,6.88,'corridor',None),
 (15.4,8.6,'living',1),(10.6,10.2,'kitchen',1),
 (19.9,8.6,'balcony',1),
]
D = [
 (8.51,5.5,0.95,'entrance'),(12.63,6.0,0.95,'entrance'),(10.57,6.72,1.0,'room'),
 (1.4,4.5,0.8,'room'),(4.2,4.5,0.8,'room'),(7.5,4.5,0.8,'room'),
 (2.0,5.7,0.9,'room'),(5.5,5.7,0.8,'room'),(7.6,5.7,0.8,'room'),(0.4,8.0,0.9,'room'),
 (12.63,4.5,0.8,'room'),(14.3,4.5,0.8,'room'),(17.5,4.5,0.8,'room'),
 (19.6,4.5,0.8,'room'),(20.7,4.5,0.8,'room'),
 (16.0,5.5,0.9,'room'),(18.0,8.6,0.9,'room'),
]

def build():
    bands = [outline.difference(outline.buffer(-FAC)), core]
    zeros = []
    for pts, th in W:
        ls = LineString([to_xy(s,t) for s,t in pts])
        if th <= 0: zeros.append(ls); continue
        bands.append(ls.buffer(th/2.0, cap_style=2, join_style=2))
    free = outline.difference(unary_union(bands))
    polys = list(free.geoms) if isinstance(free,MultiPolygon) else [free]
    for ls in zeros:
        nxt = []
        for p in polys:
            try:
                sp = split(p, ls)
                nxt.extend(g for g in sp.geoms if g.area > 1e-6)
            except Exception:
                nxt.append(p)
        polys = nxt
    return polys

def assign(polys):
    res=[]
    for p in polys:
        lab=None
        for s,t,typ,u in L:
            if p.contains(Point(to_xy(s,t))): lab=(typ,u); break
        res.append((p,lab))
    return res

def svg(res, doors_xy, fname):
    sc=28; pad=20
    xs=[p[0] for p in outline.exterior.coords]; ys=[p[1] for p in outline.exterior.coords]
    minx,maxx=min(xs),max(xs); miny,maxy=min(ys),max(ys)
    Wd=(maxx-minx)*sc+2*pad; Ht=(maxy-miny)*sc+2*pad
    def X(x): return pad+(x-minx)*sc
    def Y(y): return Ht-pad-(y-miny)*sc
    cols={'living':'#f6d55c','kitchen':'#f08a5d','bedroom':'#b8e0d2','bathroom':'#a0c4ff',
          'storeroom':'#d0bdf4','corridor':'#e8e8e8','balcony':'#caffbf','dining':'#ffd6a5'}
    out=[f'<svg xmlns="http://www.w3.org/2000/svg" width="{Wd:.0f}" height="{Ht:.0f}">']
    out.append(f'<rect width="{Wd}" height="{Ht}" fill="white"/>')
    # facade band
    fb=outline.difference(outline.buffer(-FAC))
    for g in (fb.geoms if isinstance(fb,MultiPolygon) else [fb]):
        pts=' '.join(f'{X(x):.1f},{Y(y):.1f}' for x,y in g.exterior.coords)
        out.append(f'<polygon points="{pts}" fill="#555"/>')
    for p,lab in res:
        c=cols.get(lab[0],'#ff0000') if lab else '#ff0000'
        pts=' '.join(f'{X(x):.1f},{Y(y):.1f}' for x,y in p.exterior.coords)
        out.append(f'<polygon points="{pts}" fill="{c}" stroke="#333" stroke-width="0.5"/>')
        cc=p.representative_point()
        txt=f'{lab[0][:4]}{lab[1] if lab and lab[1] is not None else ""}' if lab else '?'
        out.append(f'<text x="{X(cc.x):.1f}" y="{Y(cc.y):.1f}" font-size="11" text-anchor="middle">{txt} {p.area:.1f}</text>')
    # core
    pts=' '.join(f'{X(x):.1f},{Y(y):.1f}' for x,y in core.exterior.coords)
    out.append(f'<polygon points="{pts}" fill="#888" stroke="black"/>')
    out.append(f'<text x="{X(10.6):.1f}" y="{Y(7.6):.1f}" font-size="10" text-anchor="middle">STAIR</text>')
    for x,y,w,k in doors_xy:
        col='#0066ff' if k=='entrance' else '#cc0000'
        out.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="3" fill="{col}"/>')
    out.append('</svg>')
    open(fname,'w').write('\n'.join(out))

if __name__=='__main__':
    res=assign(build())
    net={0:0.,1:0.}
    for p,lab in sorted(res,key=lambda r:-r[0].area):
        st=to_st((p.representative_point().x,p.representative_point().y))
        print(f'{p.area:7.2f} st=({st[0]:6.2f},{st[1]:6.2f}) {lab}')
        if lab and lab[1] is not None and lab[0]!='balcony': net[lab[1]]+=p.area
    print('NET0',round(net[0],2),'/88  NET1',round(net[1],2),'/97')
    print('unlabeled',[round(p.area,2) for p,l in res if l is None])
    doors_xy=[(to_xy(s,t)[0],to_xy(s,t)[1],w,k) for s,t,w,k in D]
    svg(res,doors_xy,'/home/agent/work/plan.svg')
