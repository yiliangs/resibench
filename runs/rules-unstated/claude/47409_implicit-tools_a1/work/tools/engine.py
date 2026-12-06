import sys, json, math
sys.path.insert(0,'/home/agent/work/tools')
from frame import *
from cores import core_group, J
from shapely.geometry import Polygon, box, LineString, Point, MultiLineString, GeometryCollection
from shapely.ops import unary_union, linemerge, polylabel
FAC=0.32
OUT=Polygon(outline_l).buffer(0)
CORES=[Polygon(p).buffer(0) for t,p in cores_l]
CORE_U=unary_union(CORES)
RINGS=[]; CORE_CELLS=[]
for gi in range(3):
    U,closed,gaps=core_group(gi)
    cc=closed.buffer(0.125,**J)
    CORE_CELLS.append(cc)
CORE_CELL_U=unary_union(CORE_CELLS)
CORE_INNER_WALLS=[
 # S
 ([(32.10,-10.74),(33.40,-10.74)],0.30),([(33.40,-10.665),(34.06,-10.665)],0.15),
 ([(34.02,-10.665),(34.02,-9.06)],0.08),([(33.315,-11.476),(33.315,-10.74)],0.17),
 # M
 ([(34.02,6.39),(34.02,8.16)],0.12),([(33.395,8.08),(34.02,8.08)],0.16),
 # N
 ([(32.29,26.015),(33.44,26.015)],0.31),([(33.44,25.935),(34.09,25.935)],0.15),
 ([(34.03,24.33),(34.03,25.86)],0.12),([(33.35,26.17),(33.35,26.70)],0.18),
]
def R(x0,y0,x1,y1): return box(min(x0,x1),min(y0,y1),max(x0,x1),max(y0,y1))
def U(*ps): return unary_union(ps)
class Plan:
    def __init__(s):
        s.cells=[]; s.doors=[]; s.open=set(); s.extra_walls=[]; s.thick={}
    def cell(s,name,unit,typ,geom,lab=None):
        g=geom.intersection(OUT).difference(CORE_CELL_U)
        for c in s.cells: g=g.difference(c['g'])
        g=g.buffer(0)
        s.cells.append(dict(name=name,unit=unit,type=typ,g=g,lab=lab)); return g
    def opn(s,a,b): s.open.add(frozenset((a,b)))
    def door(s,x,y,w=0.9,kind='room'): s.doors.append(((x,y),w,kind))
def lines_of(g):
    if g.is_empty: return []
    if g.geom_type=='LineString': return [g]
    if g.geom_type in('MultiLineString','GeometryCollection'):
        out=[]
        for h in g.geoms: out+=lines_of(h)
        return out
    return []
def build_walls(P, t_unit=0.12, t_demis=0.25):
    walls=[]
    byname={c['name']:c for c in P.cells}
    ob=OUT.exterior
    n=len(P.cells)
    for i in range(n):
        for k in range(i+1,n):
            a,b=P.cells[i],P.cells[k]
            if a['g'].distance(b['g'])>1e-6: continue
            inter=a['g'].boundary.intersection(b['g'].boundary)
            ls=lines_of(inter)
            if not ls: continue
            uu=unary_union(ls)
            m=linemerge(uu) if uu.geom_type=='MultiLineString' else uu
            for L in lines_of(m):
                if L.length<0.02: continue
                key=frozenset((a['name'],b['name']))
                if key in P.open: t=0.0
                elif key in P.thick: t=P.thick[key]
                elif a['unit']==b['unit'] and a['unit'] is not None: t=t_unit
                else: t=t_demis
                cs=list(L.coords)
                # trim ends on outline
                for idx,nb in ((0,1),(-1,-2)):
                    p=Point(cs[idx])
                    if ob.distance(p)<1e-6:
                        q=cs[nb]; dx,dy=q[0]-p.x,q[1]-p.y; d=math.hypot(dx,dy)
                        tr=min(FAC/2,d*0.5)
                        cs[idx]=(p.x+dx/d*tr,p.y+dy/d*tr)
                walls.append(dict(path=cs,t=t,pair=(a['name'],b['name'])))
    for cc in CORE_CELLS:
        walls.append(dict(path=list(cc.exterior.coords),t=0.25,pair=('core','ring')))
    for p,t in CORE_INNER_WALLS: walls.append(dict(path=p,t=t,pair=('core','inner')))
    for p,t in P.extra_walls: walls.append(dict(path=p,t=t,pair=('extra','')))
    return walls
def emulate(P,walls):
    inner=OUT.buffer(-FAC,**J)
    wb=[]
    for w in walls:
        t=w['t'] if w['t']>0 else 0.002
        wb.append(LineString(w['path']).buffer(t/2,cap_style=2,join_style=2))
    W=unary_union(wb)
    sp=inner.difference(W).difference(CORE_U)
    comps=list(sp.geoms) if sp.geom_type=='MultiPolygon' else [sp]
    return comps,W
def report(P,walls,prog):
    comps,W=emulate(P,walls)
    res=[];unl=[]
    used=set()
    for c in P.cells:
        lp=c['lab'] or polylabel(c['g'].buffer(-0.2) if not c['g'].buffer(-0.2).is_empty else c['g'],0.01)
        if not isinstance(lp,Point): lp=Point(lp)
        c['labpt']=lp
        hit=[i for i,q in enumerate(comps) if q.contains(lp)]
        if not hit: print('LABEL NOT IN SPACE',c['name']); continue
        i=hit[0]
        if i in used: print('TWO LABELS SAME SPACE',c['name'])
        used.add(i)
        c['area']=comps[i].area; c['space']=comps[i]
    for i,q in enumerate(comps):
        if i not in used and q.area>0.005: unl.append(q)
    print('unlabelled spaces:',[(round(q.area,3),round(q.centroid.x,2),round(q.centroid.y,2)) for q in unl])
    units={}
    for c in P.cells:
        if c['unit'] is None: continue
        units.setdefault(c['unit'],[]).append(c)
    for u in sorted(units):
        net=sum(c.get('area',0) for c in units[u] if c['type']!='balcony')
        bal=sum(c.get('area',0) for c in units[u] if c['type']=='balcony')
        tgt=prog[u]
        print(f"unit {u}: net {net:.1f} target {tgt} ({(net/tgt-1)*100:+.1f}%) balcony {bal:.1f}")
        for c in units[u]: print(f"    {c['name']:10s} {c['type']:9s} {c.get('area',0):6.2f}")
    for c in P.cells:
        if c['unit'] is None: print('public',c['name'],round(c.get('area',0),2))
    cov=(unary_union([c['space'] for c in P.cells if 'space' in c]+[W,OUT.difference(OUT.buffer(-FAC,**J)),CORE_U]).intersection(OUT).area)/OUT.area
    print('coverage',round(cov*100,2))
    return comps,W
