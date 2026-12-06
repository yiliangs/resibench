import json, math, sys
from shapely.geometry import Polygon, MultiPolygon, box, LineString, Point, GeometryCollection
from shapely.ops import unary_union, polygonize, split
from shapely import affinity
import numpy as np

INP = json.load(open('/home/agent/work/input.json'))
def poly(p):
    if isinstance(p, dict): return Polygon(p['exterior'], p.get('holes', []))
    return Polygon(p)
ANG = math.degrees(math.atan2(5.51, 31.5-4.93))
def rot(g): return affinity.rotate(g, -ANG, origin=(0,0))
def unrot(g): return affinity.rotate(g, ANG, origin=(0,0))
O = poly(INP['outline'])
CORES = [poly(c['polygon']) for c in INP['cores']]

def wall_band(path, t):
    ls = LineString(path)
    if t <= 0: return None
    return ls.buffer(t/2.0, cap_style=2, join_style=2)

def door_rect(at, width, walls, facade):
    # find wall whose centreline passes near 'at'
    p = Point(at)
    best=None; bd=1e9
    for w in walls:
        ls = LineString(w['path'])
        d = ls.distance(p)
        if d < bd: bd=d; best=w
    if best is None or bd > 0.3:
        return None
    ls = LineString(best['path'])
    # project point, get tangent
    pr = ls.project(p)
    eps=0.01
    a = ls.interpolate(max(0,pr-eps)); b = ls.interpolate(min(ls.length,pr+eps))
    tx, ty = b.x-a.x, b.y-a.y
    n = math.hypot(tx,ty); tx,ty = tx/n, ty/n
    t = best['thickness'] if best['thickness']>0 else 0.1
    L = t/2 + 0.05
    # rectangle along wall (length=width along tangent, thickness across)
    cx,cy = at
    nx,ny = -ty,tx
    w2=width/2
    pts=[(cx+tx*w2+nx*L, cy+ty*w2+ny*L),(cx+tx*w2-nx*L, cy+ty*w2-ny*L),
         (cx-tx*w2-nx*L, cy-ty*w2-ny*L),(cx-tx*w2+nx*L, cy-ty*w2+ny*L)]
    return Polygon(pts)

def analyze(layout, verbose=True):
    facade = layout['facade']
    walls = layout['walls']
    bands = [wall_band(w['path'], w['thickness']) for w in walls]
    bands = [b for b in bands if b is not None]
    sub = unary_union(bands + CORES)
    inner = O.buffer(-facade, join_style=2)
    rem = inner.difference(sub)
    # split by zero-thickness walls
    zero = [LineString(w['path']) for w in walls if w['thickness']==0]
    polys = list(rem.geoms) if isinstance(rem,(MultiPolygon,GeometryCollection)) else [rem]
    polys = [p for p in polys if isinstance(p,Polygon)]
    for zl in zero:
        new=[]
        for p in polys:
            if p.intersects(zl):
                try:
                    r = split(p, zl)
                    new += [g for g in r.geoms if isinstance(g,Polygon)]
                except Exception:
                    new.append(p)
            else: new.append(p)
        polys=new
    # assign labels
    res=[]
    used=set()
    for lab in layout['labels']:
        pt = Point(lab['at'])
        hit=None
        for i,p in enumerate(polys):
            if p.contains(pt):
                hit=i; break
        if hit is None:
            res.append((lab, None, 0.0)); continue
        used.add(hit)
        res.append((lab, hit, polys[hit].area))
    # per unit
    units={}
    for lab,idx,a in res:
        u = lab.get('unit')
        if u is None: continue
        if lab['type'] != 'balcony':
            units.setdefault(u, []).append((lab['type'], a))
    coverage = sum(p.area for p in polys) + sub.intersection(O).area + (O.area-inner.area)
    if verbose:
        print('=== labels ===')
        for lab,idx,a in res:
            print(f"  u{lab.get('unit')} {lab['type']:10s} area={a:7.2f} {'OK' if idx is not None else 'NO SPACE'}")
        print('=== unit totals ===')
        for u in sorted(units):
            tot=sum(a for _,a in units[u])
            tgt=[p['net_area'] for p in INP['programme'] if p['unit_index']==u][0]
            rooms=[p['rooms'] for p in INP['programme'] if p['unit_index']==u][0]
            nbed=sum(1 for t,_ in units[u] if t in('bedroom','living'))
            kit=sum(1 for t,_ in units[u] if t=='kitchen')
            print(f"  unit {u}: net={tot:7.2f} target={tgt} dev={100*(tot-tgt)/tgt:+.1f}%  rooms={nbed+0.5*kit} (target {rooms})")
        unused=[p.area for i,p in enumerate(polys) if i not in used]
        print('unused pieces:', [round(a,2) for a in sorted(unused,reverse=True)[:15]], 'total', round(sum(unused),2))
        print(f'coverage ~ {100*coverage/O.area:.2f}%  (outline {O.area:.1f})')
    return res, polys, used

if __name__=='__main__':
    layout=json.load(open(sys.argv[1]))
    analyze(layout)
