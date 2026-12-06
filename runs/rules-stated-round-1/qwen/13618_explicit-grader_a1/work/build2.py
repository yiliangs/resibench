import json, math
from shapely.geometry import Polygon, box, LineString, Point
from shapely.ops import unary_union, polygonize

inp = json.load(open('input.json'))
fr = json.load(open('frame.json'))
theta=fr['theta']; minx=fr['minx']; miny=fr['miny']
t=math.radians(-theta)
def to_frame(p):
    x,y=p; return (x*math.cos(t)-y*math.sin(t)-minx, x*math.sin(t)+y*math.cos(t)-miny)
def from_frame(p):
    u,v=p; u+=minx; v+=miny; s=math.radians(theta)
    return (round(u*math.cos(s)-v*math.sin(s),2), round(u*math.sin(s)+v*math.cos(s),2))
outline_f=Polygon([to_frame(p) for p in inp['outline']])
cores_f=[Polygon([to_frame(p) for p in c['polygon']]) for c in inp['cores']]
cores_u=unary_union(cores_f)
FACADE=0.3
inner=outline_f.buffer(-FACADE,join_style=2)
free=inner.difference(cores_u)
S2=cores_f[1].bounds; S3=cores_f[2].bounds; S1=cores_f[0].bounds

def clip(p): return p.intersection(free)

def build_cells(CL,CR,v_bot,v2top,v3L,v3R):
    cells=[]
    def add(poly,ty,u=None):
        p=clip(poly)
        if p.geom_type=='Polygon': ps=[p]
        else: ps=list(p.geoms)
        for g in ps:
            if g.area>0.05: cells.append((g,ty,u))
    # ---- corridor ----
    corr=box(CL,v_bot,CR,S3[3])
    corr=corr.union(box(0,v_bot,CL,S2[1]))          # below-S2 landing
    corr=corr.union(box(0,S2[1],S2[0],S2[3]))       # left-of-S2
    corr=corr.union(box(S2[2],8.7,CL,10.0))         # right-of-S2 stub
    corr=corr.union(box(S3[2],25.3,CL,26.6))        # right-of-S3 stub
    add(corr,'corridor',None)
    # ---- unit4 bottom band ----
    u4=box(0,0,13,v_bot)
    add(u4.intersection(box(0,0,5.0,v_bot)),'bedroom',4)
    add(u4.intersection(box(5.0,0,13,4.5)),'living',4)
    add(u4.intersection(box(5.0,4.5,6.5,v_bot)),'corridor',4)
    add(u4.intersection(box(6.5,4.5,9.0,v_bot)),'bathroom',4)
    add(u4.intersection(box(9.0,4.5,13,v_bot)),'kitchen',4)
    # ---- unit1 mid-left ----
    u1=box(0,S2[3],CL,S3[1])
    add(u1.intersection(box(0,0,5.0,14.5)),'bedroom',1)
    add(u1.intersection(box(0,14.5,5.0,20.9)),'living',1)
    add(u1.intersection(box(0,20.9,5.0,30)),'bedroom',1)
    add(u1.intersection(box(5.0,0,13,17.5)),'kitchen',1)
    add(u1.intersection(box(5.0,17.5,13,30)),'bathroom',1)
    # ---- unit2 right-lower ----
    u2=box(CR,v_bot,13,v2top)
    add(u2.intersection(box(0,0,10.3,12.0)),'living',2)
    add(u2.intersection(box(10.3,0,13,12.0)),'kitchen',2)
    add(u2.intersection(box(0,12.0,10.3,17.5)),'bedroom',2)
    add(u2.intersection(box(10.3,12.0,13,17.5)),'bathroom',2)
    add(u2.intersection(box(0,17.5,10.3,40)),'bedroom',2)
    add(u2.intersection(box(10.3,17.5,13,40)),'corridor',2)
    # ---- unit3 wrap ----
    u3=box(0,S3[3],CL,v3L).union(box(CL,S3[3],CR,v3L)).union(box(CR,v2top,13,v3R))
    add(u3.intersection(box(0,0,5.0,31.5)),'bedroom',3)
    add(u3.intersection(box(0,31.5,5.0,40)),'bedroom',3)
    add(u3.intersection(box(5.0,0,CL,31.0)),'kitchen',3)
    add(u3.intersection(box(CL,0,10.3,31.0)),'living',3)
    add(u3.intersection(box(10.3,0,13,31.0)),'bathroom',3)
    add(u3.intersection(box(CL,31.0,13,40)),'corridor',3)
    # ---- unit0 top ----
    u0=box(0,v3L,CL,50).union(box(CR,v3R,13,50)).union(box(CL,v3L,CR,50)).union(box(0,S1[3],13,50))
    add(u0.intersection(box(0,0,5.0,38.5)),'bathroom',0)
    add(u0.intersection(box(5.0,0,8.0,41.275)),'corridor',0)
    add(u0.intersection(box(8.0,0,13,38.5)),'bedroom',0)
    add(u0.intersection(box(8.0,38.5,13,43.69)),'bedroom',0)
    add(u0.intersection(box(0,43.69,5.0,46.0)),'bedroom',0)
    add(u0.intersection(box(5.0,43.69,13,46.0)),'living',0)
    add(u0.intersection(box(0,46.0,5.0,50)),'bedroom',0)
    add(u0.intersection(box(5.0,46.0,9.0,50)),'kitchen',0)
    add(u0.intersection(box(9.0,46.0,13,50)),'bathroom',0)
    return cells

def derive(cells):
    rings=[]
    for p,ty,u in cells: rings.append(p.exterior)
    lines=unary_union(rings+[inner.exterior]+[c.exterior for c in cores_f])
    segs=list(lines.geoms) if hasattr(lines,'geoms') else [lines]
    def cell_of(pt):
        for p,ty,u in cells:
            if p.contains(pt): return (ty,u)
        return (None,None)
    walls=[]; inner_b=inner.boundary
    for seg in segs:
        cs=list(seg.coords)
        for a,b in zip(cs[:-1],cs[1:]):
            mid=Point(((a[0]+b[0])/2,(a[1]+b[1])/2))
            if inner_b.distance(mid)<0.02: continue
            dx=b[0]-a[0]; dy=b[1]-a[1]; L=math.hypot(dx,dy)
            if L<0.05: continue
            nx=-dy/L*0.06; ny=dx/L*0.06
            c1=cell_of(Point(mid.x+nx,mid.y+ny)); c2=cell_of(Point(mid.x-nx,mid.y-ny))
            if c1==(None,None) and c2==(None,None): continue
            th=0.2 if c1[1]!=c2[1] else 0.12
            walls.append(((a,b),th,c1,c2))
    return walls

def net_areas(cells,walls):
    bands=[LineString([a,b]).buffer(th/2,cap_style=2,join_style=2) for (a,b),th,_,_ in walls if th>0]
    fac=outline_f.difference(inner)
    occ=unary_union(bands+[fac]+cores_f)
    space=outline_f.difference(occ)
    comps=[g for g in (space.geoms if hasattr(space,'geoms') else [space]) if g.area>0.05]
    ua={}; rep=[]
    for p,ty,u in cells:
        pt=p.representative_point()
        f=[c for c in comps if c.contains(pt)]
        a=f[0].area if f else 0
        rep.append((ty,u,a,p))
        if u is not None and ty!='balcony': ua[u]=ua.get(u,0)+a
    return ua,rep,comps

def evaluate(params):
    cells=build_cells(*params)
    walls=derive(cells)
    ua,rep,comps=net_areas(cells,walls)
    devs={u:100*(ua.get(u,0)-inp['programme'][u]['net_area'])/inp['programme'][u]['net_area'] for u in range(5)}
    return devs,ua,rep,comps,cells,walls

if __name__=='__main__':
    import sys
    params=(6.3,7.65,6.5,21.0,36.0,35.0)
    devs,ua,rep,comps,cells,walls=evaluate(params)
    for ty,u,a,p in rep: print(f'{ty:10s} u={u} {a:6.2f}')
    print('--- units ---')
    for u in sorted(ua): print(f'unit{u}: {ua[u]:6.2f} dev{devs[u]:+5.1f}%')
    print('components',len(comps),'free',round(sum(c.area for c in comps),1))
