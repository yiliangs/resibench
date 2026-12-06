import json, math, sys
import numpy as np
from shapely.geometry import Polygon, LineString, Point, MultiPoint, box
from shapely.ops import unary_union, split
from shapely import affinity
from shapely.validation import make_valid

INP = json.load(open('/home/agent/work/input.json'))
OUTLINE = Polygon(INP['outline'])
def _p(p):
    if isinstance(p, dict): return Polygon(p['exterior'], p.get('holes', []))
    return Polygon(p)
CORES = [(c['type'], _p(c['polygon'])) for c in INP['cores']]
CORE_U = unary_union([p for _, p in CORES])
PLATE = INP['plate_area']

AA = math.radians(39.55); BB = math.radians(45.30)
UA = np.array([math.cos(AA), math.sin(AA)]); VA = np.array([-math.sin(AA), math.cos(AA)])
UB = np.array([math.cos(BB), math.sin(BB)]); VB = np.array([-math.sin(BB), math.cos(BB)])

def w(f, s, t):
    u, v = (UA, VA) if f == 'A' else (UB, VB)
    p = s*u + t*v
    return (round(float(p[0]), 4), round(float(p[1]), 4))
def R(f, s0, s1, t0, t1):
    return Polygon([w(f,s0,t0), w(f,s1,t0), w(f,s1,t1), w(f,s0,t1)])
def U(*ps): return unary_union(list(ps))

FACADE = 0.30
T_DEM = 0.25; T_INT = 0.15; T_CORE = 0.20
SP = 1.80                      # spine width
LA = 4.16 - SP                 # left spine bottom (frame A t)
LB = -0.45 - SP                # right spine bottom (frame B t)
S1 = 25.30                     # unit4 | unit1 boundary (frame A s)
S2 = 35.70                     # unit1 | unit5 boundary (frame B s)

CORR = [
    R('A', 10.74, 30.60, LA, 4.16),
    R('A', 19.42, 23.16, 4.16, 6.15),
    R('A', 29.80, 32.20, 0.70, 4.16),
    R('B', 32.00, 48.10, LB, -0.45),
    R('B', 37.69, 41.52, -0.45, 1.45),
]
CORR_POLY = U(*CORR).intersection(OUTLINE).difference(CORE_U)

CELLS = []
def add(name, unit, typ, *geoms): CELLS.append([name, unit, typ, U(*geoms)])

# ---- unit 0 : 2.5 room, NW left ----
add('u0_loggia', 0, 'balcony', R('A',10.74,12.86, 4.16,9.68))
add('u0_hall',   0, 'corridor', R('A',12.86,19.39, 4.16,5.66))
add('u0_bath',   0, 'bathroom', R('A',17.26,19.39, 5.66,7.68))
add('u0_store',  0, 'storeroom', R('A',15.06,17.26, 5.66,7.68))
add('u0_living', 0, 'living', R('A',12.86,17.26, 7.68,20.0), R('A',12.86,15.06, 5.66,7.68))
add('u0_kitchen',0, 'kitchen', R('A',17.26,20.96, 7.68,11.16))
add('u0_bed',    0, 'bedroom', R('A',17.26,20.96, 11.16,20.0))

# ---- unit 3 : 3.5 room, NW middle ----
add('u3_hall',   3, 'corridor', R('A',23.16,33.20, 4.16,5.90), R('A',32.20,33.20, 2.60,5.90), R('B',33.17,37.69, -0.45,2.00))
add('u3_kitchen',3, 'kitchen', R('A',23.78,26.80, 5.90,8.60))
add('u3_bed1',   3, 'bedroom', R('A',23.78,26.80, 8.60,20.0))
add('u3_living', 3, 'living', R('A',26.80,30.20, 5.90,20.0))
add('u3_bath1',  3, 'bathroom', R('A',30.20,33.20, 5.90,8.40))
add('u3_store',  3, 'storeroom', R('A',30.20,32.20, 8.40,20.0))
add('u3_bed2',   3, 'bedroom', R('B',33.17,37.07, 3.60,20.0), R('A',32.20,33.20, 8.40,20.0))
add('u3_bath2',  3, 'bathroom', R('B',33.17,35.20, 2.00,3.60))
add('u3_hall2',  3, 'corridor', R('B',35.20,37.07, 2.00,3.60))

# ---- unit 2 : 2.5 room, NW right ----
add('u2_hall',   2, 'corridor', R('B',41.52,44.03, -0.45,3.04), R('B',44.03,48.10, -0.45,0.55))
add('u2_living', 2, 'living', R('B',40.03,44.03, 3.04,20.0))
add('u2_bed',    2, 'bedroom', R('B',44.03,48.10, 6.05,20.0))
add('u2_kitchen',2, 'kitchen', R('B',44.03,48.10, 2.55,6.05))
add('u2_bath',   2, 'bathroom', R('B',44.03,46.03, 0.55,2.55))
add('u2_store',  2, 'storeroom', R('B',46.03,48.10, 0.55,2.55))
add('u2_loggia', 2, 'balcony', R('B',48.10,50.15, -0.45,4.90))

# ---- unit 4 : 5.5 room, SE left ----
add('u4_bedA',   4, 'bedroom', R('A',9.91,12.86, -9.0,-3.50), R('A',12.86,14.20, -9.0,-2.67))
add('u4_bedB',   4, 'bedroom', R('A',13.50,17.10, -9.0,-2.67))
add('u4_bedC',   4, 'bedroom', R('A',17.10,20.70, -9.0,-2.67))
add('u4_living', 4, 'living', R('A',20.70,S1, -9.0,-1.17))
add('u4_bedD',   4, 'bedroom', R('A',9.91,12.86, -3.50,LA))
add('u4_hall',   4, 'corridor', R('A',12.86,20.70, -2.67,-1.07), R('A',14.60,16.20, -1.07,LA))
add('u4_store',  4, 'storeroom', R('A',12.86,14.60, -1.07,LA))
add('u4_bath1',  4, 'bathroom', R('A',16.20,18.45, -1.07,LA))
add('u4_bath2',  4, 'bathroom', R('A',18.45,20.70, -1.07,LA))
add('u4_kitchen',4, 'kitchen', R('A',20.70,S1, -1.17,LA))

# ---- unit 1 : 3.5 room, SE middle ----
add('u1_bedA',   1, 'bedroom', R('A',S1,28.80, -10.5,-3.37))
add('u1_living', 1, 'living', R('A',28.80,33.80, -10.5,-3.37))
add('u1_bedB',   1, 'bedroom', R('B',31.80,S2, -14.0,-6.95))
add('u1_hall',   1, 'corridor', R('A',S1,33.80, -3.37,-1.77), R('A',26.90,28.50, -1.77,5.0),
                               R('B',31.80,S2, -6.95,-5.35))
add('u1_kitchen',1, 'kitchen', R('B',31.80,S2, -5.35,LB))
add('u1_bath1',  1, 'bathroom', R('A',28.50,30.60, -1.77,5.0))
add('u1_store',  1, 'storeroom', R('A',30.60,33.80, -1.77,5.0))
add('u1_bath2',  1, 'bathroom', R('A',S1,26.90, -1.77,5.0))

# ---- unit 5 : 5.5 room, SE right ----
add('u5_bedA',   5, 'bedroom', R('B',S2,39.40, -14.0,-6.85))
add('u5_bedB',   5, 'bedroom', R('B',39.40,42.40, -14.0,-6.85))
add('u5_bedC',   5, 'bedroom', R('B',42.40,45.40, -14.0,-6.85))
add('u5_bedD',   5, 'bedroom', R('B',48.10,50.90, -14.0,-7.70), R('B',50.15,50.90, -7.70,-6.80))
add('u5_living', 5, 'living', R('B',45.40,48.10, -14.0,LB), R('B',48.10,50.15, -7.70,-3.80))
add('u5_hall',   5, 'corridor', R('B',S2,45.40, -6.85,-5.25), R('B',40.60,42.20, -5.25,LB))
add('u5_store',  5, 'storeroom', R('B',S2,38.20, -5.25,LB))
add('u5_bath3',  5, 'bathroom', R('B',38.20,40.60, -5.25,LB))
add('u5_bath1',  5, 'bathroom', R('B',42.20,43.60, -5.25,LB))
add('u5_kitchen',5, 'kitchen', R('B',43.60,45.40, -5.25,LB))
add('u5_store2', 5, 'storeroom', R('B',48.10,50.15, -3.80,-0.45))

def build_cells():
    out = []; prev = CORR_POLY
    for name, unit, typ, g in CELLS:
        p = g.intersection(OUTLINE).difference(CORE_U).difference(CORR_POLY).difference(prev)
        out.append([name, unit, typ, make_valid(p)]); prev = U(prev, p)
    return out, prev

if __name__ == '__main__':
    cells, covered = build_cells()
    left = OUTLINE.difference(CORE_U).difference(covered)
    print('corridor centreline', round(CORR_POLY.area,2))
    tot = {}
    for name, unit, typ, p in cells:
        print(f'{name:14s} u{unit} {typ:10s} {p.area:7.2f}  {p.geom_type}')
        if unit is not None: tot[unit] = tot.get(unit,0)+p.area
    print('unit centreline totals', {k:round(v,1) for k,v in sorted(tot.items())})
    print('LEFTOVER', round(left.area,2))
    gs = left.geoms if hasattr(left,'geoms') else [left]
    for g in sorted(gs, key=lambda g:-g.area)[:20]:
        if g.area < 0.05: continue
        c = g.representative_point()
        sa = float(np.dot([c.x,c.y],UA)); ta = float(np.dot([c.x,c.y],VA))
        sb = float(np.dot([c.x,c.y],UB)); tb = float(np.dot([c.x,c.y],VB))
        print(f'   {g.area:6.2f} ({c.x:6.2f},{c.y:6.2f}) A({sa:6.2f},{ta:6.2f}) B({sb:6.2f},{tb:6.2f})')
