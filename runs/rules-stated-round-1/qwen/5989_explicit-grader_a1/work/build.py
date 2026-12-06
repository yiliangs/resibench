import json, math, sys
import numpy as np
from shapely.geometry import Polygon, LineString, Point, MultiLineString, box
from shapely.ops import unary_union, polygonize
from shapely.prepared import prep
from shapely import affinity
import design as D
from design import R, w, U, OUTLINE, CORES, CORE_U, FACADE, T_DEM, T_INT, T_CORE, PLATE

OPEN_PAIRS = set()      # (nameA,nameB) pairs with zero-thickness separation

def segs(geom):
    if geom.is_empty: return []
    if geom.geom_type == 'LineString': return [geom]
    if geom.geom_type in ('MultiLineString','GeometryCollection'):
        out=[]
        for g in geom.geoms: out += segs(g)
        return out
    return []

def build_walls(cells):
    bounds = [c[3].boundary for c in cells if not c[3].is_empty] + [D.CORR_POLY.boundary]
    net = unary_union(bounds)
    net = net.difference(OUTLINE.boundary.buffer(0.004))
    lines = segs(net)
    pre = [(c[0], c[1], prep(c[3])) for c in cells if not c[3].is_empty]
    precore = prep(CORE_U); precorr = prep(D.CORR_POLY)
    def side(pt):
        if not OUTLINE.contains(pt): return ('out', None)
        if precore.contains(pt): return ('core', None)
        if precorr.contains(pt): return ('corr', None)
        for n,u,pp in pre:
            if pp.contains(pt): return (n,u)
        return ('none', None)
    raw = []
    STEP = 0.08
    for ln in lines:
        cs = list(ln.coords)
        for a,b in zip(cs[:-1], cs[1:]):
            L = math.dist(a,b)
            if L < 0.02: continue
            d = ((b[0]-a[0])/L, (b[1]-a[1])/L)
            n = (-d[1], d[0])
            k = max(1, int(math.ceil(L/STEP)))
            for j in range(k):
                u0 = L*j/k; u1 = L*(j+1)/k
                m = (a[0]+d[0]*(u0+u1)/2, a[1]+d[1]*(u0+u1)/2)
                p1 = Point(m[0]+0.05*n[0], m[1]+0.05*n[1])
                p2 = Point(m[0]-0.05*n[0], m[1]-0.05*n[1])
                s1, s2 = side(p1), side(p2)
                if 'out' in (s1[0], s2[0]): continue
                if s1[0] == s2[0]: continue
                names = tuple(sorted([s1[0], s2[0]]))
                if names in OPEN_PAIRS: t = 0.0
                elif 'core' in names:
                    t = 0.0 if 'corr' in names else T_CORE
                elif 'corr' in names:
                    t = 0.0 if names == ('corr','corr') else T_DEM
                elif s1[1] == s2[1]: t = T_INT
                else: t = T_DEM
                pa = (a[0]+d[0]*u0, a[1]+d[1]*u0)
                pb = (a[0]+d[0]*u1, a[1]+d[1]*u1)
                raw.append((pa,pb,t,names))
    # merge collinear pieces with same thickness & same neighbour pair
    raw.sort(key=lambda r: (r[2], r[3]))
    walls = []
    used = [False]*len(raw)
    groups = {}
    for i,(a,b,t,names) in enumerate(raw):
        ang = round(math.degrees(math.atan2(b[1]-a[1], b[0]-a[0])) % 180, 3)
        # line key: normal distance from origin
        d = (math.cos(math.radians(ang+90)), math.sin(math.radians(ang+90)))
        off = round(a[0]*d[0]+a[1]*d[1], 3)
        groups.setdefault((t,names,ang,off), []).append((a,b))
    for (t,names,ang,off), pieces in groups.items():
        d = (math.cos(math.radians(ang)), math.sin(math.radians(ang)))
        iv = sorted([(min(np.dot(a,d),np.dot(b,d)), max(np.dot(a,d),np.dot(b,d))) for a,b in pieces])
        merged=[]
        for lo,hi in iv:
            if merged and lo <= merged[-1][1]+0.02: merged[-1][1] = max(merged[-1][1], hi)
            else: merged.append([lo,hi])
        n = (math.cos(math.radians(ang+90)), math.sin(math.radians(ang+90)))
        for lo,hi in merged:
            if hi-lo < 0.02: continue
            lo -= 0.05; hi += 0.05
            p = (round(lo*d[0]+off*n[0],2), round(lo*d[1]+off*n[1],2))
            q = (round(hi*d[0]+off*n[0],2), round(hi*d[1]+off*n[1],2))
            if t <= 0: continue
            walls.append({'path':[list(p),list(q)], 'thickness':t, '_names':names})
    return walls

def door_rect(at, width, walls):
    best=None; bd=1e9
    for wl in walls:
        ln = LineString(wl['path'])
        dd = ln.distance(Point(at))
        if dd < bd: bd=dd; best=wl
    ln = LineString(best['path']); cs=list(ln.coords)
    # direction of nearest segment
    p = Point(at); proj = ln.interpolate(ln.project(p))
    seg_d = None
    for a,b in zip(cs[:-1],cs[1:]):
        s = LineString([a,b])
        if s.distance(p) <= bd+1e-6:
            L = math.dist(a,b); seg_d = ((b[0]-a[0])/L,(b[1]-a[1])/L); break
    if seg_d is None:
        a,b = cs[0],cs[-1]; L=math.dist(a,b); seg_d=((b[0]-a[0])/L,(b[1]-a[1])/L)
    dx,dy = seg_d; nx,ny = -dy,dx
    th = max(best['thickness'],0.10)+0.06
    hw = width/2; ht = th/2
    cx,cy = at
    pts = [(cx+dx*hw+nx*ht, cy+dy*hw+ny*ht), (cx+dx*hw-nx*ht, cy+dy*hw-ny*ht),
           (cx-dx*hw-nx*ht, cy-dy*hw-ny*ht), (cx-dx*hw+nx*ht, cy-dy*hw+ny*ht)]
    return Polygon(pts), best

def convert(cells, walls, doors, labels):
    band = OUTLINE.difference(OUTLINE.buffer(-FACADE, join_style=2))
    solid = [band, CORE_U]
    for wl in walls:
        if wl['thickness'] > 0:
            solid.append(LineString(wl['path']).buffer(wl['thickness']/2, cap_style=2, join_style=2))
    solid = U(*solid)
    drects = [door_rect(d['at'], d['width'], walls)[0] for d in doors]
    free = OUTLINE.difference(solid)
    free_nd = free.difference(U(*drects)) if drects else free
    parts = [g for g in (free_nd.geoms if hasattr(free_nd,'geoms') else [free_nd]) if g.geom_type=='Polygon']
    rooms = []
    for lb in labels:
        pt = Point(lb['at'])
        hit = [g for g in parts if g.contains(pt)]
        if not hit:
            rooms.append(None); continue
        rooms.append(max(hit, key=lambda g:g.area))
    return parts, rooms, drects, solid, band

def adjacency(rooms, drects):
    adj = {i:set() for i in range(len(rooms))}
    for dr in drects:
        touch = [i for i,r in enumerate(rooms) if r is not None and r.distance(dr) < 0.03]
        for i in touch:
            for j in touch:
                if i!=j: adj[i].add(j)
    return adj

# ------------------------------------------------------------------ doors
DOORS = []
def door(f,s,t,width,kind): DOORS.append({'at':[round(v,2) for v in w(f,s,t)], 'width':width, 'kind':kind})
# unit 0
door('A',15.50,4.16,1.00,'entrance')
door('A',14.00,5.66,0.90,'room'); door('A',16.10,5.66,0.80,'room'); door('A',18.30,5.66,0.80,'room')
door('A',17.26,9.40,0.90,'room'); door('A',17.26,12.50,0.90,'room'); door('A',12.86,8.00,0.90,'room')
# unit 3
door('A',26.00,4.16,1.00,'entrance')
door('A',25.30,5.90,0.90,'room'); door('A',28.50,5.90,0.90,'room'); door('A',31.70,5.90,0.80,'room')
door('A',26.80,10.50,0.90,'room'); door('A',30.20,10.00,0.80,'room')
door('B',36.10,3.60,0.90,'room'); door('B',34.20,2.00,0.80,'room')
# unit 2
door('B',42.60,-0.45,1.00,'entrance')
door('B',42.80,3.04,0.90,'room'); door('B',45.00,0.55,0.80,'room'); door('B',47.00,0.55,0.80,'room')
door('B',44.03,4.50,0.90,'room'); door('B',44.03,8.00,0.90,'room')
# unit 4
door('A',15.40,D.LA,1.00,'entrance')
door('A',13.55,-2.67,0.90,'room'); door('A',16.80,-2.67,0.90,'room'); door('A',19.00,-2.67,0.90,'room')
door('A',12.86,-1.90,0.90,'room'); door('A',20.70,-1.90,0.90,'room'); door('A',23.00,-1.17,0.90,'room')
door('A',16.20,0.50,0.80,'room'); door('A',19.50,-1.07,0.80,'room'); door('A',14.60,0.50,0.80,'room')
# unit 1
door('A',27.70,D.LA,1.00,'entrance')
door('A',26.20,-3.37,0.90,'room'); door('A',30.00,-3.37,0.90,'room')
door('B',34.50,-6.95,0.90,'room'); door('B',34.50,-5.35,0.90,'room')
door('A',29.50,-1.77,0.80,'room'); door('A',26.90,0.30,0.80,'room'); door('A',31.50,-1.77,0.80,'room')
# unit 5
door('B',41.40,D.LB,1.00,'entrance')
door('B',38.00,-6.85,0.90,'room'); door('B',41.40,-6.85,0.90,'room'); door('B',44.00,-6.85,0.90,'room')
door('B',45.40,-6.05,0.90,'room'); door('B',49.10,-7.70,0.90,'room'); door('B',49.10,-3.80,0.80,'room')
door('B',37.50,-5.25,0.80,'room'); door('B',39.60,-5.25,0.80,'room'); door('B',42.90,-5.25,0.80,'room')
door('B',48.10,3.70,0.90,'room')
door('B',44.50,-5.25,0.90,'room')

def main():
    # merge u3_hall2 into u3_hall
    for c in D.CELLS:
        if c[0]=='u3_hall': c[2]='corridor'
    D.CELLS = [c for c in D.CELLS if c[0]!='u3_hall2']
    for c in D.CELLS:
        if c[0]=='u3_hall': c[3] = U(c[3], R('B',35.20,37.07,2.00,3.60))
    # widen unit4 bedA so its door to the hall fits
    for c in D.CELLS:
        if c[0]=='u4_bedB': c[3] = R('A',14.20,17.45,-9.0,-2.67)
        if c[0]=='u4_bedC': c[3] = R('A',17.45,20.70,-9.0,-2.67)
    cells, covered = D.build_cells()
    labels = [{'at':[round(v,2) for v in c[3].representative_point().coords[0]], 'type':c[2], 'unit':c[1]} for c in cells if not c[3].is_empty]
    cc = D.CORR_POLY.representative_point()
    labels.append({'at':[round(cc.x,2),round(cc.y,2)], 'type':'corridor'})
    walls = build_walls(cells)
    parts, rooms, drects, solid, band = convert(cells, walls, DOORS, labels)
    print('walls', len(walls), 'doors', len(DOORS), 'spaces', len(parts), 'labels', len(labels))
    miss = [labels[i] for i,r in enumerate(rooms) if r is None]
    print('unmatched labels', miss)
    net = {}
    for i,lb in enumerate(labels):
        r = rooms[i]
        a = r.area if r is not None else 0
        if lb.get('unit') is not None and lb['type']!='balcony':
            net[lb['unit']] = net.get(lb['unit'],0)+a
        print(f"{lb['type']:10s} u{lb.get('unit')} {a:7.2f}")
    print('NET', {k:round(v,1) for k,v in sorted(net.items())})
    tgt = {u['unit_index']:u['net_area'] for u in D.INP['programme']}
    for k,v in sorted(net.items()):
        print(f'  unit {k}: {v:.1f} vs {tgt[k]}  ({(v/tgt[k]-1)*100:+.1f}%)')
    corr_area = sum(rooms[i].area for i,lb in enumerate(labels) if lb.get('unit') is None and rooms[i])
    print('public corridor', round(corr_area,2), '=', round(corr_area/PLATE*100,2),'%')
    cov = U(*[r for r in rooms if r], CORE_U, solid, *drects).area
    print('coverage', round(cov/PLATE*100,2), '%')
    out = {'facade':FACADE,
           'walls':[{'path':wl['path'],'thickness':wl['thickness']} for wl in walls],
           'labels':[{k:v for k,v in lb.items() if v is not None} for lb in labels],
           'doors':DOORS}
    json.dump(out, open('/home/agent/work/layout.json','w'))
    return cells, walls, rooms, labels, parts, drects

if __name__ == '__main__':
    main()
