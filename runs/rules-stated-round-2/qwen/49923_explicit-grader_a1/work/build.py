import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, split
from collections import defaultdict

inp = json.load(open('/home/agent/work/input.json'))
theta = math.radians(55.0)
u = (math.cos(theta), math.sin(theta))
v = (math.sin(theta), -math.cos(theta))
P0 = (0.0, 10.28)
SMIN = -1.4122045239263212

def to_st(p):
    dx, dy = p[0]-P0[0], p[1]-P0[1]
    return (dx*u[0]+dy*u[1]-SMIN, dx*v[0]+dy*v[1])

def to_xy(s, t):
    s = s + SMIN
    return (P0[0]+s*u[0]+t*v[0], P0[1]+s*u[1]+t*v[1])

def R(s0, s1, t0, t1):
    return box(s0, t0, s1, t1)

outline = Polygon(inp['outline'])
outline_st = Polygon([to_st(p) for p in inp['outline']])
cores_st = []
for c in inp['cores']:
    p = c['polygon']
    if isinstance(p, dict):
        cores_st.append(Polygon([to_st(q) for q in p['exterior']],
                                [[to_st(q) for q in h] for h in p['holes']]))
    else:
        cores_st.append(Polygon([to_st(q) for q in p]))
cores_union = unary_union(cores_st)

S1 = 35.6493
FAC = 0.30
CT = 6.957
STUB_TOP = 8.31
LOW_TOP = 5.6      # lower units' corridor-side boundary
HALL_B = 4.4       # lower halls bottom

rooms = []
def add(name, unit, poly, label):
    rooms.append((name, unit, poly, label))

# ================= unit 0 (3.5, 82) lower side s 0..17.8 =================
add('bedroom', 0, R(0.0,3.6,0,CT), (1.8,3.0))
add('bedroom', 0, R(3.6,6.6,0,4.55), (5.1,2.2))
add('storeroom',0, R(6.6,8.4,0,3.6), (7.5,1.8))
add('hall',    0, R(3.6,8.4,4.55,LOW_TOP) | R(6.6,8.4,3.6,4.55), (5.0,5.1))
add('living',  0, R(8.4,13.4,0,LOW_TOP), (10.9,2.6))
add('kitchen', 0, R(13.4,15.65,0,3.6), (14.5,1.7))
add('bath',    0, R(15.65,17.8,0,HALL_B), (16.7,2.2))
add('hall',    0, R(13.4,15.65,3.6,LOW_TOP) | R(15.65,17.8,HALL_B,LOW_TOP), (16.7,5.0))
# ================= unit 1 (3.5, 82) lower side s 17.8..S1 =================
add('bath',    1, R(17.8,20.2,0,HALL_B), (19.0,2.2))
add('kitchen', 1, R(20.2,22.1,0,3.6), (21.15,1.8))
add('hall',    1, R(17.8,22.1,HALL_B,LOW_TOP) | R(20.2,22.1,3.6,HALL_B), (19.95,5.0))
add('living',  1, R(22.1,27.1,0,LOW_TOP), (24.6,2.6))
add('hall',    1, R(27.1,31.9,HALL_B,LOW_TOP), (29.5,5.0))
add('balcony', 1, R(27.1,28.0,0,HALL_B), (27.55,2.2))
add('bedroom', 1, R(28.0,31.9,0,HALL_B), (29.95,2.2))
add('bedroom', 1, R(31.9,S1,0,CT), (33.7,3.0))
# ================= unit 4 (2.5, 50) upper side s 0..7.05 =================
add('bath',    4, R(0.0,2.5,STUB_TOP,10.85) | R(0.0,1.6,CT,STUB_TOP), (1.25,9.5))
add('hall',    4, R(2.5,4.36,STUB_TOP,10.85), (3.4,9.5))
add('kitchen', 4, R(4.36,5.8,STUB_TOP,10.85), (5.08,9.5))
add('bedroom', 4, R(0.0,3.5,10.85,16), (1.75,13.4))
add('living',  4, R(3.5,7.05,10.85,16) | R(5.8,7.05,9.755,10.85), (5.27,13.4))
# ================= unit 2 (3.5, 82) upper side s 7.05..17.3 =================
add('bath',    2, R(7.05,9.24,9.755,12.2), (8.14,11.0))
add('hall',    2, R(9.24,12.31,9.755,11.3) | R(9.24,10.29,11.3,12.2) | R(11.02,12.31,8.362,9.755), (10.75,10.5))
add('bedroom', 2, R(7.05,10.25,12.2,17.3), (8.65,14.7))
add('bedroom', 2, R(10.29,12.9,11.3,16), (11.6,13.6))
add('balcony', 2, R(10.29,11.53,16,17.3), (10.91,16.6))
add('kitchen', 2, R(12.31,17.3,CT,9.4), (14.8,8.1))
add('living',  2, R(12.9,17.3,9.4,16) | R(12.31,12.9,9.4,11.3), (15.1,12.7))
# ================= unit 3 (3.5, 83) upper side s 17.3..28.5 =================
add('bath',    3, R(17.3,19.83,CT,11.3), (18.56,9.0))
add('bedroom', 3, R(17.3,19.83,11.3,16), (18.56,13.6))
add('kitchen', 3, R(19.83,23.2254,CT,10.0) | R(23.2254,24.5253,8.355,9.755), (21.5,8.4))
add('living',  3, R(19.83,23.2254,10.0,16), (21.5,13.0))
add('hall',    3, R(23.2254,28.75,9.755,10.95) | R(23.2254,24.5253,10.95,12.5) | R(24.5253,24.7056,10.95,12.5), (26.0,10.35))
add('bedroom', 3, R(24.7056,27.95,10.95,17.3), (26.3,14.0))
add('balcony', 3, R(27.95,28.5,10.95,17.3), (28.22,14.0))
add('balcony', 3, R(23.2254,24.7056,12.5,17.3), (23.96,14.9))
# ================= unit 5 (2.5, 50) upper side s 28.5..S1 =================
add('living',  5, R(28.5,32.2,10.85,16) | R(28.5,29.63,9.766,10.85), (30.35,13.4))
add('bedroom', 5, R(32.2,S1,10.85,16), (33.9,13.4))
add('kitchen', 5, R(29.63,31.2,STUB_TOP,10.85), (30.4,9.5))
add('hall',    5, R(31.2,32.96,STUB_TOP,10.85), (32.08,9.5))
add('bath',    5, R(32.96,S1,STUB_TOP,10.85) | R(34.1,S1,CT,STUB_TOP), (34.5,9.5))
# ================= corridors =================
add('corridor', None, R(3.6,31.9,LOW_TOP,CT), (17.0,6.3))
add('corridor', None, R(1.6,5.9435,CT,STUB_TOP), (3.7,7.6))
add('corridor', None, R(29.63,34.1,CT,STUB_TOP), (31.9,7.6))

open_pairs = {frozenset([('kitchen',i),('living',i)]) for i in range(6)}

def edge_segments(poly):
    segs = []
    def ring_edges(ring):
        cs = list(ring.coords)
        for a,b in zip(cs[:-1],cs[1:]):
            if a!=b: segs.append((a,b))
    polys = poly.geoms if poly.geom_type=='MultiPolygon' else [poly]
    for g in polys:
        ring_edges(g.exterior)
        for h in g.interiors: ring_edges(h)
    return segs

ob = outline_st.boundary
cb = cores_union.boundary
def on_outline(a,b):
    m = ((a[0]+b[0])/2,(a[1]+b[1])/2)
    return ob.distance(Point(a))<0.09 and ob.distance(Point(b))<0.09 and ob.distance(Point(m))<0.09

lines = defaultdict(list)
for name,unit,poly,label in rooms:
    for a,b in edge_segments(poly):
        if abs(a[1]-b[1])<1e-9:
            lines[('h',round(a[1],6))].append((min(a[0],b[0]),max(a[0],b[0]),(name,unit)))
        elif abs(a[0]-b[0])<1e-9:
            lines[('v',round(a[0],6))].append((min(a[1],b[1]),max(a[1],b[1]),(name,unit)))

walls_st = []
for (orient,c), ivs in lines.items():
    pts = sorted({p for lo,hi,_ in ivs for p in (lo,hi)})
    for lo,hi in zip(pts[:-1],pts[1:]):
        if hi-lo<1e-9: continue
        mid = (lo+hi)/2
        owners = {o for l,h,o in ivs if l<=mid<=h}
        if not owners: continue
        if orient=='h': a,b=(lo,c),(hi,c)
        else: a,b=(c,lo),(c,hi)
        if len(owners)>=2:
            if len(owners)==2 and frozenset(owners) in open_pairs:
                th = 0.0
            elif len({u for _,u in owners})>1:
                th = 0.15
            else:
                th = 0.12
            walls_st.append((a,b,th))
        else:
            if on_outline(a,b): continue
            walls_st.append((a,b,0.15))

walls_st.append(((10.9316,CT),(10.9316,9.755),0.177))
walls_st.append(((24.6155,CT),(24.6155,9.755),0.180))
walls_st = [(a,b,0.2 if (th>0 and abs(a[1]-b[1])<1e-9 and abs(a[1]-9.755)<1e-6) else th) for a,b,th in walls_st]

def merge_walls(walls):
    groups = defaultdict(list)
    for a,b,th in walls:
        if abs(a[1]-b[1])<1e-9:
            groups[('h',round(a[1],6),round(th,6))].append((min(a[0],b[0]),max(a[0],b[0])))
        elif abs(a[0]-b[0])<1e-9:
            groups[('v',round(a[0],6),round(th,6))].append((min(a[1],b[1]),max(a[1],b[1])))
        else:
            raise ValueError('non-axis-aligned wall')
    out=[]
    for (kind,c,th), ivs in groups.items():
        ivs.sort()
        merged=[]
        for lo,hi in ivs:
            if hi-lo<1e-9: continue
            if merged and lo<=merged[-1][1]+1e-6:
                merged[-1][1]=max(merged[-1][1],hi)
            else:
                merged.append([lo,hi])
        for lo,hi in merged:
            if kind=='h': out.append(((lo,c),(hi,c),th))
            else: out.append(((c,lo),(c,hi),th))
    return out
walls_st = merge_walls(walls_st)

facade_band = outline_st.difference(outline_st.buffer(-FAC))
bands = [LineString([a,b]).buffer(th/2, cap_style=2) for a,b,th in walls_st if th>0]
zero = [LineString([a,b]) for a,b,th in walls_st if th==0]
solid = unary_union([facade_band, cores_union]+bands)
free = outline_st.difference(solid)
faces = list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
final_faces=[]
for f in faces:
    parts=[f]
    for ln in zero:
        nxt=[]
        for g in parts:
            if g.intersects(ln):
                try:
                    nxt.extend(split(g, ln).geoms)
                except Exception:
                    nxt.append(g)
            else:
                nxt.append(g)
        parts=nxt
    final_faces.extend(parts)

def face_for(label):
    p = Point(label)
    for f in final_faces:
        if f.contains(p): return f
    return None

print('=== room areas ===')
unit_areas = defaultdict(float)
hall_areas = defaultdict(float)
for name,unit,poly,label in rooms:
    f = face_for(label)
    if f is None:
        print('!! no face for', name, unit, label); continue
    if name!='balcony': unit_areas[unit]+=f.area
    if name=='hall' and unit is not None: hall_areas[unit]+=f.area
    print(f'unit {str(unit):4s} {name:10s} face={f.area:7.2f}')
targets={0:82,1:82,2:82,3:83,4:50,5:50}
for uu in sorted(targets):
    a=unit_areas[uu]; ok=abs(a-targets[uu])<=0.10*targets[uu]
    hs=hall_areas[uu]/a*100 if a else 0
    print(f'unit {uu}: net {a:.2f} target {targets[uu]} {"OK" if ok else "FAIL"} hall {hs:.1f}%')
print('corridor:', round(unit_areas[None],2), 'share', round(unit_areas[None]/outline.area*100,2),'%')

doors=[]
def D(s,t,w,k): doors.append((s,t,w,k))
D(10.9,LOW_TOP,0.95,'entrance')   # u0
D(24.6,LOW_TOP,0.95,'entrance')   # u1
D(9.75,9.755,0.95,'entrance')     # u2
D(26.9,9.755,0.95,'entrance')     # u3
D(3.36,STUB_TOP,0.95,'entrance')  # u4
D(32.08,STUB_TOP,0.95,'entrance') # u5
D(7.0,CT,1.0,'room')
D(27.2,CT,1.0,'room')
D(5.9435,7.6,1.0,'room')
D(29.63,7.7,1.0,'room')
# u0
D(3.6,5.1,0.85,'room'); D(5.1,4.55,0.85,'room'); D(7.5,3.6,0.85,'room')
D(8.4,5.1,0.85,'room'); D(13.4,4.6,0.85,'room'); D(16.7,HALL_B,0.85,'room')
# u1
D(19.0,HALL_B,0.85,'room'); D(22.1,5.0,0.85,'room'); D(27.1,5.0,0.85,'room')
D(29.95,HALL_B,0.85,'room'); D(31.9,5.0,0.85,'room'); D(28.0,2.2,0.85,'room')
# u4
D(2.5,9.5,0.85,'room'); D(2.95,10.85,0.85,'room'); D(3.93,10.85,0.85,'room'); D(4.36,9.5,0.85,'room')
# u2
D(9.24,11.0,0.85,'room'); D(9.7,12.2,0.85,'room'); D(11.3,11.3,0.85,'room')
D(12.31,10.5,0.85,'room'); D(10.9,16.0,0.85,'room')
# u3
D(23.2254,11.6,0.85,'room'); D(23.8,9.755,0.85,'room'); D(26.3,10.95,0.85,'room')
D(19.83,10.6,0.85,'room'); D(19.83,13.6,0.85,'room'); D(27.95,14.0,0.85,'room')
D(23.9,12.5,0.85,'room'); D(24.7056,14.0,0.85,'room')
# u5
D(31.2,9.5,0.85,'room'); D(32.96,9.5,0.85,'room')
D(32.55,10.85,0.85,'room'); D(31.65,10.85,0.85,'room')

def r2(p): return [round(p[0],2),round(p[1],2)]
out={'facade':FAC,'walls':[],'labels':[],'doors':[]}
for a,b,th in walls_st:
    out['walls'].append({'path':[r2(to_xy(*a)),r2(to_xy(*b))],'thickness':round(th,2)})
typemap={'hall':'corridor','bath':'bathroom'}
for name,unit,poly,label in rooms:
    rec={'at':r2(to_xy(*label)),'type':typemap.get(name,name)}
    if unit is not None: rec['unit']=unit
    out['labels'].append(rec)
for s,t,w,k in doors:
    out['doors'].append({'at':r2(to_xy(s,t)),'width':w,'kind':k})
json.dump(out, open('/home/agent/work/layout.json','w'), indent=1)
print('walls:',len(out['walls']),'labels:',len(out['labels']),'doors:',len(out['doors']))
