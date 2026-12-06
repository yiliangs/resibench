import json, math, sys
from shapely.geometry import Polygon, MultiPolygon, LineString, MultiLineString, box, Point
from shapely.ops import unary_union, polygonize, split
from shapely import affinity
from shapely.validation import make_valid
from shapely import set_precision
def snap(g): return set_precision(g, 1e-6)

D = json.load(open('/home/agent/work/input.json'))
TH = 23.0
FAC = 0.3
OUT = Polygon(D['outline'])
def core_poly(c):
    p=c['polygon']
    return Polygon(p['exterior'], p.get('holes',[])) if isinstance(p,dict) else Polygon(p)
CORES = [core_poly(c) for c in D['cores']]
CORE_U = unary_union(CORES)
USABLE = OUT.difference(CORE_U)

def R(p):  # original -> rotated
    return affinity.rotate(p, -TH, origin=(0,0))
def B(p):  # rotated -> original
    return affinity.rotate(p, TH, origin=(0,0))
OUTR = snap(R(OUT).simplify(0.05, preserve_topology=True))
CORESR = [snap(R(c)) for c in CORES]
CORE_UR = snap(unary_union(CORESR))
USABLER = snap(OUTR.difference(CORE_UR))

def clip(g):
    return g.intersection(USABLER)

# ---- design spec (rotated frame) ----
# rooms: list of dicts {unit, type, geom(rotated rect or poly)}
# corridor: list of geoms (unit None)
def rect(x0,y0,x1,y1): return box(x0,y0,x1,y1)

def build(spec_rooms, spec_corr, wall_dem=0.2, wall_int=0.12, wall_core=0.2):
    rooms=[]
    for unit,typ,g in spec_rooms:
        gg = clip(g)
        if gg.is_empty or gg.area<0.3:
            continue
        parts = list(gg.geoms) if gg.geom_type=='MultiPolygon' else [gg]
        for p in parts:
            if p.area>0.3:
                rooms.append({'unit':unit,'type':typ,'poly':snap(p),'nom':snap(g)})
    corr=[]
    corrnom=[]
    for g in spec_corr:
        gg = clip(g)
        if gg.is_empty: continue
        corr.append(snap(gg)); corrnom.append(snap(g))
    corr_u = snap(unary_union(corr)) if corr else Polygon()
    corr_nom = snap(unary_union(corrnom)) if corrnom else Polygon()
    # subtract corridor from rooms
    for r in rooms:
        r['poly'] = snap(r['poly'].difference(corr_u))
    # derive walls from NOMINAL adjacency (exact rectilinear edges)
    walls=[]
    allr = rooms[:]
    n=len(allr)
    for i in range(n):
        for j in range(i+1,n):
            a=allr[i]['nom']; b=allr[j]['nom']
            if not a.intersects(b): continue
            sh = a.boundary.intersection(b.boundary)
            if sh.is_empty or sh.length<0.05: continue
            ua,ub=allr[i]['unit'],allr[j]['unit']
            t = wall_int if (ua is not None and ua==ub) else wall_dem
            walls.append((sh,t))
    # corridor adjacency walls (nominal)
    for r in rooms:
        if corr_nom.is_empty: break
        sh = r['nom'].boundary.intersection(corr_nom.boundary)
        if not sh.is_empty and sh.length>0.05:
            walls.append((sh, wall_dem))
    # core adjacency walls: full core exterior rings seal every core
    for cp in CORESR:
        walls.append((LineString(cp.exterior.coords), wall_core))
    # extra sealing: clipped adjacency (catches slanted facade interior edges)
    for i in range(n):
        for j in range(i+1,n):
            a=allr[i]['poly']; bb=allr[j]['poly']
            if not a.intersects(bb): continue
            sh=a.boundary.intersection(bb.boundary)
            if sh.is_empty or sh.length<0.05: continue
            ua,ub=allr[i]['unit'],allr[j]['unit']
            t = wall_int if (ua is not None and ua==ub) else wall_dem
            walls.append((sh,t))
    for r in rooms:
        if corr_u.is_empty: break
        sh=r['poly'].boundary.intersection(corr_u.boundary)
        if not sh.is_empty and sh.length>0.05:
            walls.append((sh, wall_dem))
    # extend walls past endpoints to guarantee junction overlap
    def extend(g, e=0.15):
        ls = list(g.geoms) if g.geom_type in ('MultiLineString','GeometryCollection') else [g]
        out=[]
        for l in ls:
            if l.geom_type!='LineString' or l.length<0.05: continue
            c=list(l.coords)
            if len(c)<2: continue
            import math
            def ext(p,q,d):
                dx,dy=q[0]-p[0],q[1]-p[1]; L=math.hypot(dx,dy)
                if L<1e-9: return p
                return (p[0]-dx/L*d, p[1]-dy/L*d)
            c[0]=ext(c[1],c[0],e)
            c[-1]=ext(c[-2],c[-1],e)
            out.append(LineString(c))
        return unary_union(out) if out else g
    # long continuous grid walls to seal main boundaries robustly
    grid=[
        (LineString([(23.4,-6.6),(23.4,35.6)]),0.2),
        (LineString([(24.8,-5.4),(24.8,3.8)]),0.2),
        (LineString([(24.8,8.16),(24.8,20.43)]),0.2),
        (LineString([(24.8,25.22),(24.8,35.6)]),0.2),
        (LineString([(24.8,8.16),(36.6,8.16)]),0.2),
        (LineString([(24.8,20.43),(36.6,20.43)]),0.2),
        (LineString([(24.8,3.8),(36.6,3.8)]),0.2),
        (LineString([(30.0,8.16),(30.0,20.43)]),0.12),
        (LineString([(30.0,-5.4),(30.0,3.8)]),0.12),
        (LineString([(27.95,20.43),(27.95,25.22)]),0.2),
        (LineString([(27.95,25.22),(39.0,25.22)]),0.2),
    ]
    walls+=grid
    # net faces
    bands = unary_union([g.buffer(t/2.0+0.002, cap_style=3, join_style=1) for g,t in walls]) if walls else Polygon()
    inner = OUTR.buffer(-FAC)
    netregion = inner.difference(CORE_UR).difference(bands)
    faces = [p for p in (netregion.geoms if netregion.geom_type=='MultiPolygon' else [netregion]) if p.area>0.3]
    return rooms, corr_u, walls, faces, bands

def report(rooms, corr_u, walls, faces, bands):
    # match faces to rooms by centroid
    print('=== rooms intended vs net faces ===')
    tot_net=0
    for r in rooms:
        c=r['poly'].representative_point()
        match=[f for f in faces if f.contains(c)]
        area = match[0].area if match else 0
        if r['unit'] is not None and r['type']!='balcony': tot_net += area
        print('unit %s %-10s centerline %6.2f  net %6.2f  %s'%(r['unit'],r['type'],r['poly'].area,area,'' if match else 'NO FACE'))
    print('corridor centerline %.2f'%corr_u.area)
    # corridor net
    cn=0
    if not corr_u.is_empty:
        c=corr_u.representative_point()
        for f in faces:
            if f.contains(c): cn=f.area
    print('corridor net approx %.2f'%cn)
    print('total unit net %.2f'%tot_net)
    # coverage
    cover = unary_union(faces+[CORE_UR, bands, OUTR.difference(OUTR.buffer(-FAC))])
    print('coverage %.2f / %.2f = %.3f'%(cover.area, OUTR.area, cover.area/OUTR.area))
    print('num faces', len(faces))
    return tot_net

if __name__=='__main__':
    pass
