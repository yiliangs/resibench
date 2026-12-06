import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
import geom

DU, DV = 4.81, -9.09
def to_orig(U, V):
    return geom.inv((U - DU, V - DV))

FAC = 0.2
outline_s = [(geom.rot(p)[0]+DU, geom.rot(p)[1]+DV) for p in geom.outline]
OUT = Polygon(outline_s)
CORES = []
for c in geom.cores:
    cp = geom.core_poly(c)
    CORES.append(Polygon([(geom.rot(p)[0]+DU, geom.rot(p)[1]+DV) for p in cp.exterior.coords]))
CORE_U = unary_union(CORES)

W = []
def wall(path, t): W.append((path, t))

# boundary / core walls
wall([(11.7,1.34),(11.7,10.97)], 0.2)
wall([(13.62,10.97),(13.62,15.46)], 0.2)
wall([(11.7,11.07),(13.62,11.07)], 0.2)
wall([(18.9,5.15),(18.9,15.46)], 0.2)
wall([(16.43,10.97),(16.43,15.46)], 0.2)
wall([(16.43,11.07),(18.9,11.07)], 0.2)
wall([(11.7,5.3),(18.9,5.3)], 0.2)
wall([(18.9,5.15),(27.45,5.15)], 0.2)
wall([(0.0,7.95),(11.7,7.95)], 0.2)

# unit 0 (NW, 84): hall band V11.0-12.2 + stub U10.7-11.7; beds V8.05-11.0; living/kitchen V12.2+
wall([(0.0,11.0),(10.7,11.0)], 0.1)
wall([(3.4,12.2),(11.7,12.2)], 0.1)
wall([(3.9,7.95),(3.9,11.0)], 0.1)
wall([(7.3,7.95),(7.3,11.0)], 0.1)
wall([(10.7,7.95),(10.7,11.0)], 0.1)
wall([(3.4,11.0),(3.4,12.2)], 0.1)
wall([(7.6,12.2),(7.6,15.46)], 0.1)
wall([(11.7,11.17),(11.7,15.46)], 0.1)
# unit 1 (SW, 74): hall band V4.7-5.8 + stub U10.0-11.7 V5.8-7.95
wall([(0.0,4.7),(11.7,4.7)], 0.1)
wall([(2.6,5.8),(11.7,5.8)], 0.1)
wall([(3.4,1.34),(3.4,4.7)], 0.1)
wall([(6.4,1.34),(6.4,4.7)], 0.1)
wall([(2.6,4.7),(2.6,7.95)], 0.1)
wall([(4.6,5.8),(4.6,7.95)], 0.1)
wall([(10.0,5.8),(10.0,7.95)], 0.1)
# unit 2 (SE, 57)
wall([(11.7,4.1),(15.6,4.1)], 0.1)
wall([(15.6,1.34),(15.6,5.3)], 0.1)
wall([(20.6,1.34),(20.6,5.15)], 0.0)
wall([(24.0,1.34),(24.0,5.15)], 0.1)
wall([(24.0,3.3),(27.45,3.3)], 0.1)
# unit 3 (NE, 84)
wall([(18.9,8.9),(27.45,8.9)], 0.1)
wall([(18.9,10.1),(27.45,10.1)], 0.1)
wall([(21.9,5.15),(21.9,8.9)], 0.1)
wall([(24.85,5.15),(24.85,8.9)], 0.1)
wall([(22.4,10.1),(22.4,15.46)], 0.1)
wall([(18.9,13.1),(22.4,13.1)], 0.1)

L = []
def lab(U,V,t,u=None): L.append((U,V,t,u))
lab(13.0,8.0,'corridor')
lab(3.0,13.5,'living',0); lab(9.5,13.5,'kitchen',0)
lab(2.0,9.5,'bedroom',0); lab(5.6,9.5,'bedroom',0); lab(9.0,9.5,'bedroom',0)
lab(12.8,13.0,'bathroom',0); lab(6.0,11.6,'corridor',0)
lab(8.5,2.8,'living',1); lab(7.5,6.8,'kitchen',1)
lab(1.7,2.8,'bedroom',1); lab(4.9,2.8,'bedroom',1)
lab(1.3,6.0,'bathroom',1); lab(3.6,6.8,'storeroom',1); lab(7.0,5.2,'corridor',1)
lab(11.0,6.8,'corridor',1)
lab(13.8,2.8,'bedroom',2); lab(18.0,2.8,'living',2); lab(22.3,2.8,'kitchen',2)
lab(25.6,4.3,'bathroom',2); lab(25.6,2.3,'storeroom',2); lab(13.8,4.7,'corridor',2)
lab(20.4,7.0,'bedroom',3); lab(23.3,7.0,'bedroom',3); lab(26.0,7.0,'bathroom',3)
lab(24.8,12.5,'living',3); lab(20.6,14.2,'kitchen',3); lab(20.6,11.5,'bedroom',3)
lab(17.6,13.0,'storeroom',3); lab(23.0,9.5,'corridor',3)

D = []
def door(U,V,w,k): D.append((U,V,w,k))
door(11.7,9.0,1.0,'entrance')
door(11.7,6.5,1.0,'entrance')
door(18.9,9.5,1.0,'entrance')
door(14.0,5.3,1.0,'entrance')
door(2.0,11.0,0.8,'room'); door(5.6,11.0,0.8,'room'); door(9.0,11.0,0.8,'room')
door(5.0,12.2,0.9,'room'); door(9.5,12.2,0.9,'room'); door(11.7,11.5,0.8,'room')
door(3.0,4.7,0.8,'room'); door(4.9,4.7,0.8,'room'); door(8.5,4.7,0.9,'room')
door(7.5,5.8,0.8,'room'); door(2.6,5.2,0.8,'room'); door(3.6,5.8,0.8,'room')
door(11.0,5.8,0.9,'room')
door(13.8,4.1,0.8,'room'); door(15.6,4.7,0.9,'room')
door(24.0,4.3,0.8,'room'); door(24.0,2.3,0.8,'room')
door(20.4,8.9,0.8,'room'); door(23.3,8.9,0.8,'room'); door(26.0,8.9,0.8,'room')
door(24.0,10.1,0.9,'room'); door(20.6,10.1,0.8,'room'); door(22.4,14.2,0.8,'room')
door(18.9,14.2,0.8,'room')

def build():
    bands, zero = [], []
    for path,t in W:
        ls = LineString(path)
        if t == 0: zero.append(ls)
        else: bands.append(ls.buffer(t/2, cap_style=2, join_style=2))
    facade = OUT.difference(OUT.buffer(-FAC))
    free = OUT.difference(unary_union(bands+[facade]+CORES))
    lab_region = free
    for zl in zero:
        lab_region = lab_region.difference(zl.buffer(1e-4, cap_style=2))
    return free, lab_region, bands, facade

def regions(poly):
    if poly.geom_type == 'Polygon': return [poly]
    return [g for g in poly.geoms if g.area > 1e-6]

def check(verbose=True):
    free, lab_region, bands, facade = build()
    regs = regions(lab_region)
    assigned = {}
    for (U,V,t,u) in L:
        hit = [i for i,r in enumerate(regs) if r.contains(Point(U,V))]
        if len(hit)!=1: print('LABEL MISS', U,V,t,u, hit)
        else: assigned[hit[0]] = (t,u)
    net = {}
    for i,r in enumerate(regs):
        if i in assigned:
            t,u = assigned[i]
            if u is not None: net[u] = net.get(u,0)+r.area
            if verbose: print(f'{t:10s} u={u} area={r.area:6.2f}')
        elif verbose and r.area>0.3:
            print(f'UNUSED area={r.area:.2f} at={r.centroid.x:.2f},{r.centroid.y:.2f}')
    print('NET', {k:round(v,2) for k,v in sorted(net.items())}, 'targets', [p['net_area'] for p in geom.prog])
    doorcuts = []
    for (U,V,w,k) in D:
        best=None
        for path,t in W:
            if t==0: continue
            pts=list(LineString(path).coords)
            for a,b in zip(pts[:-1],pts[1:]):
                seg=LineString([a,b])
                if seg.distance(Point(U,V))<t/2+0.02:
                    dx,dy=b[0]-a[0],b[1]-a[1]; n=math.hypot(dx,dy); dx,dy=dx/n,dy/n
                    best=(U,V,dx,dy,t); break
            if best: break
        if best is None:
            print('DOOR NOT ON WALL',U,V,k); continue
        u0,v0,dx,dy,t=best
        cut=LineString([(u0-dx*w/2,v0-dy*w/2),(u0+dx*w/2,v0+dy*w/2)]).buffer(t/2+0.03, cap_style=2)
        doorcuts.append(cut)
    du = unary_union(doorcuts)
    openfree = OUT.difference(unary_union([facade]+CORES+[b.difference(du) for b in bands]))
    conns = regions(openfree)
    def comp_of(U,V):
        for i,c in enumerate(conns):
            if c.contains(Point(U,V)): return i
        return None
    pub = comp_of(13.0,8.0)
    unitcomps={}
    for (U,V,t,u) in L:
        if u is None: continue
        unitcomps.setdefault(u,set()).add(comp_of(U,V))
    print('public comp', pub, 'unit comps', {k:sorted(x) for k,x in unitcomps.items()})
    return net

if __name__=='__main__':
    check()
