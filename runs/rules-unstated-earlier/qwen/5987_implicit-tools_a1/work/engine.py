import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon, GeometryCollection
from shapely.ops import unary_union, split
from shapely import affinity

def wall_band(path, t):
    if t<=0: return None
    ls=LineString(path)
    return ls.buffer(t/2.0, cap_style=2, join_style=2)

def regions(outline, facade, walls, cores):
    interior=outline.buffer(-facade)
    pos=[wall_band(w['path'],w['thickness']) for w in walls if w['thickness']>0]
    free=interior
    if pos: free=free.difference(unary_union(pos))
    if cores: free=free.difference(unary_union(cores))
    # split by zero-thickness walls
    zeros=[LineString(w['path']) for w in walls if w['thickness']<=0]
    def split_all(geom, line):
        parts=[]
        geoms=list(geom.geoms) if geom.geom_type in ('MultiPolygon','GeometryCollection') else [geom]
        for g in geoms:
            if g.geom_type!='Polygon': continue
            try:
                r=split(g,line)
                parts.extend(list(r.geoms))
            except Exception:
                parts.append(g)
        return parts
    for ln in zeros:
        free=split_all(free,ln)
    if not isinstance(free,list):
        free=list(free.geoms) if hasattr(free,'geoms') else [free]
    regs=[g for g in free if g.geom_type=='Polygon' and g.area>1e-6]
    return regs

def assign(regs, labels):
    out=[]
    for L in labels:
        p=Point(L['at'])
        hit=None
        for r in regs:
            if r.covers(p):
                hit=r;break
        out.append((L,hit))
    return out

def report(outline,facade,walls,cores,labels,doors=None,verbose=True):
    regs=regions(outline,facade,walls,cores)
    asg=assign(regs,labels)
    unit_area={}
    lines=[]
    used=set()
    for L,r in asg:
        if r is None:
            lines.append(f"  LABEL {L['type']} u{L.get('unit','-')} at {L['at']} -> NO REGION");continue
        used.add(id(r))
        a=r.area
        u=L.get('unit')
        key=u if u is not None else 'public'
        unit_area[key]=unit_area.get(key,0)+a
        lines.append(f"  {L['type']:9s} u{str(u):>4s} area={a:7.2f}  at {L['at']}")
    unused=[r for r in regs if id(r) not in used]
    if verbose:
        print('\n'.join(lines))
        print('  --- unit totals ---')
        for k,v in sorted(unit_area.items(),key=lambda x:str(x[0])):
            print(f'   unit {k}: {v:.2f}')
        print(f'  unused regions: {len(unused)} total {sum(r.area for r in unused):.2f}')
        for r in unused:
            c=r.centroid
            print(f'    unused area={r.area:.2f} centroid=({c.x:.2f},{c.y:.2f})')
    return unit_area, regs, asg, unused

if __name__=='__main__':
    # worked example validation
    outline=Polygon([(0,0),(14,0),(14,9),(0,9)])
    walls=[
      {'path':[[6,0],[6,9]],'thickness':0.2},
      {'path':[[11.5,0],[11.5,9]],'thickness':0.2},
      {'path':[[0,4.5],[6,4.5]],'thickness':0.12},
      {'path':[[6,5.5],[11.5,5.5]],'thickness':0.12},
      {'path':[[9,5.5],[9,9]],'thickness':0.12},
      {'path':[[6,3.5],[11.5,3.5]],'thickness':0},
    ]
    labels=[
      {'at':[3,2.3],'type':'living','unit':0},
      {'at':[3,6.7],'type':'bedroom','unit':0},
      {'at':[8.7,1.8],'type':'kitchen','unit':0},
      {'at':[8.7,4.5],'type':'corridor','unit':0},
      {'at':[7.5,7.2],'type':'bathroom','unit':0},
      {'at':[10.2,7.2],'type':'storeroom','unit':0},
      {'at':[12.7,4.5],'type':'corridor'},
    ]
    print("EXAMPLE (expected ~24.2,24.2,17.5,10.3,9.2,7.6; unit0~92.9):")
    report(outline,0.2,walls,[],labels)
