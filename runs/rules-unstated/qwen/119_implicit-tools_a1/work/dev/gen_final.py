import json, math
from shapely.geometry import Polygon, LineString, Point, box, MultiPoint
from shapely.ops import unary_union, polygonize, split
from shapely import affinity
import layout_gen as L
from model import OUT, CORE_U, FAC, band

TARGET = L.TARGET
L.BP['aw_west_y']=20.6; L.BP['aw_w']=2.0
L.BP['u4u5_y39']=8.3; L.BP['u4u5_y435']=7.1; L.BP['u4u5_y55']=6.4
L.BP['ae_y0']=5.6
GX=12.4

WALLS=[]; LABELS=[]; DOORS=[]; PIECES=[]
def w(p,t):
    WALLS.append({"path":[[round(x,2),round(y,2)] for x,y in p],"thickness":t})
def _xy(pt):
    if hasattr(pt,'x'): return (pt.x,pt.y)
    return (pt[0],pt[1])
def lab(pt,typ,unit=None):
    x,y=_xy(pt)
    d={"at":[round(x,2),round(y,2)],"type":typ}
    if unit is not None: d["unit"]=unit
    LABELS.append(d)
def door(pt,width,kind):
    x,y=_xy(pt)
    DOORS.append({"at":[round(x,2),round(y,2)],"width":width,"kind":kind})

WALLS += L.boundary_walls()
w([(GX,29.6),(GX,17.0),(12.0,15.4)],0.2)

def _lines(g):
    out=[]
    def rec(q):
        if q.is_empty: return
        if q.geom_type=='LineString': out.append(q)
        elif q.geom_type=='LinearRing': out.append(LineString(q.coords))
        elif hasattr(q,'geoms'):
            for r in q.geoms: rec(r)
    rec(g)
    return out

def poly_only(g):
    if g.geom_type in ('Polygon','MultiPolygon'): return g
    parts=[q for q in getattr(g,'geoms',[]) if q.geom_type in ('Polygon','MultiPolygon')]
    return unary_union(parts) if parts else Polygon()

def end_pts(geom):
    pts=[]
    def rec(g):
        if g.is_empty: return
        if g.geom_type=='Point': pts.append((g.x,g.y))
        elif g.geom_type in ('LineString','LinearRing'):
            c=list(g.coords); pts.append(c[0]); pts.append(c[-1])
        elif hasattr(g,'geoms'):
            for q in g.geoms: rec(q)
    rec(geom)
    return pts

def long_line(p0, p1, ext=60):
    dx,dy = p1[0]-p0[0], p1[1]-p0[1]
    n = math.hypot(dx,dy); dx,dy = dx/n, dy/n
    return LineString([(p0[0]-dx*ext,p0[1]-dy*ext),(p0[0]+dx*ext,p0[1]+dy*ext)])

def cut_area(poly, p0, p1, target, side):
    """find offset along normal so that piece on `side` of line has area=target"""
    dx,dy = p1[0]-p0[0], p1[1]-p0[1]
    n=math.hypot(dx,dy); dx,dy=dx/n,dy/n
    nx,ny = -dy,dx
    if side=='right': nx,ny=-nx,-ny
    lo,hi = -60,60
    def piece_at(t):
        q0=(p0[0]+nx*t,p0[1]+ny*t); q1=(p1[0]+nx*t,p1[1]+ny*t)
        s = 1 if side=='left' else -1
        hp = Polygon([ (q0[0]-dx*200, q0[1]-dy*200), (q1[0]+dx*200, q1[1]+dy*200),
                       (q1[0]+dx*200+nx*s*200, q1[1]+dy*200+ny*s*200),
                       (q0[0]-dx*200+nx*s*200, q0[1]-dy*200+ny*s*200) ])
        return poly_only(poly.intersection(hp))
    inc = (side=='right')
    for _ in range(45):
        mid=(lo+hi)/2
        a=piece_at(mid).area
        if (a<target) == inc: lo=mid
        else: hi=mid
    t=(lo+hi)/2
    piece = piece_at(t)
    ln = long_line((p0[0]+nx*t,p0[1]+ny*t),(p1[0]+nx*t,p1[1]+ny*t))
    return piece, ln

def subdivide(unit, poly, hall_pts, hall_w, rooms, entrance_pt, entrance_width=1.0):
    hall_p0, hall_p1 = hall_pts[0], hall_pts[-1]
    c = poly.representative_point()
    dx,dy = hall_p1[0]-hall_p0[0], hall_p1[1]-hall_p0[1]
    n=math.hypot(dx,dy); dx,dy=dx/n,dy/n
    nx,ny=-dy,dx
    if (c.x-hall_p0[0])*nx+(c.y-hall_p0[1])*ny < 0: nx,ny=-nx,-ny
    hl = LineString(hall_pts)
    side = 'left' if ((-dy)*nx+(dx)*ny) > 0 else 'right'
    off = hl.parallel_offset(hall_w, side)
    hall = poly.intersection(hl.buffer(hall_w))
    rest = poly.difference(hl.buffer(hall_w))
    hall = poly_only(hall); rest = poly_only(rest)
    if hall.is_empty or rest.is_empty:
        raise RuntimeError('hall split failed unit %s'%unit)
    for comp in _lines(poly.intersection(off)):
        w(list(comp.coords),0.12)
    hall_line = off
    PIECES.append((unit,'corridor',hall))
    door(entrance_pt, entrance_width, 'entrance')
    # subdivide rest perpendicular to hall direction
    px,py = nx, ny   # perpendicular to hall direction
    # order rooms from one end: use projection along hall direction
    def proj(pt):
        x,y=_xy(pt); return x*dx+y*dy
    corners = []
    for g in (rest.geoms if rest.geom_type=='MultiPolygon' else [rest]):
        corners += list(g.exterior.coords)
    pmin = min(corners, key=proj); pmax = max(corners, key=proj)
    # base point for cuts: pmin, direction perpendicular
    cur = rest
    prev_type=None
    for i,(typ,area,open_prev) in enumerate(rooms):
        last = (i==len(rooms)-1)
        if last:
            piece = cur; ln=None
        else:
            nd = (-py)*dx+(px)*dy
            side = 'left' if nd<0 else 'right'
            piece, ln = cut_area(cur, pmin, (pmin[0]+px,pmin[1]+py), area, side)
            if piece is None or piece.is_empty:
                print('DBG', unit, typ, 'cur', cur.area, 'target', area, 'nd', nd, 'pmin', pmin, 'perp', (px,py))
                raise RuntimeError('cut fail')
            t = 0.0 if open_prev else 0.12
            for comp in _lines(cur.intersection(ln)):
                w(list(comp.coords),t)
            cur = cur.difference(piece)
        if piece is None or piece.boundary is None:
            raise RuntimeError('none piece')
        PIECES.append((unit,typ,piece))
        hl_comps = _lines(piece.intersection(hall_line))
        if hl_comps:
            c = max(hl_comps, key=lambda q: q.length)
            mid = c.interpolate(0.5, normalized=True)
            door((mid.x,mid.y),0.8,'room')
    return hall

regs = L.unit_regions()
free = OUT.difference(CORE_U)
regs[0]=regs[0].intersection(box(-1,-1,GX,31))
# clean gross polys to free area
for k in regs: regs[k]=regs[k].intersection(free)

aw_slope=(14.6-20.6)/(12.0-0.6)
aw_dir=(1.0,aw_slope)
# u0 hall along arm north edge
subdivide(0, regs[0], [(0.0,21.8),(12.0,15.6)], 1.3,
          [('bedroom',15,False),('bedroom',13,False),('bathroom',6,False),('kitchen',11,True),('living',26,False)],
          (6.0,18.65),1.0)
# u1 hall along arm south edge
subdivide(1, regs[1], [(0.6,19.4),(12.0,13.6)], 1.4,
          [('bedroom',16,False),('bedroom',14,False),('bathroom',7,False),('kitchen',12,True),('living',30,False)],
          (6.0,16.56),1.0)
# u2 hall along south (u2u3 wall)
y19=L.BP['u2u3_y19']; y33=y19+L.BP['u2u3_slope']*14
subdivide(2, regs[2], [(19.0,y19),(33.0,y33)], 1.3,
          [('bathroom',6,False),('bedroom',14,False),('bedroom',12,False),('kitchen',10,True),('living',24,False)],
          (19.0,14.0),1.0)
# u3 hall along north
subdivide(3, regs[3], [(19.0,y19),(33.0,y33)], 1.4,
          [('bathroom',6,False),('bedroom',13,False),('bedroom',14,False),('kitchen',12,True),('living',28,False)],
          (33.0,8.8),1.0)
# u4 hall along south (east arm north wall)
subdivide(4, regs[4], [(36.9,6.9),(43.5,6.9),(55.5,10.5)], 1.2,
          [('bedroom',15,False),('bedroom',13,False),('bathroom',6,False),('kitchen',11,True),('living',28,False)],
          (41.0,6.9),1.0)
# u5 hall along north (east arm south wall)
subdivide(5, regs[5], [(33.0,5.6),(43.5,5.6),(55.5,9.2)], 1.1,
          [('bathroom',6,False),('bedroom',14,False),('bedroom',12,False),('kitchen',11,True),('living',27,False)],
          (40.0,5.6),1.0)

# ---- post-process: assign each real face to the piece it overlaps most ----
from model import band as _band
fb = OUT.difference(OUT.buffer(-FAC))
obs = unary_union([fb, CORE_U] + [_band(w['path'], w['thickness']) for w in WALLS])
freeF = OUT.difference(obs)
polys=[p for p in polygonize(unary_union([OUT.boundary, freeF.boundary])) if p.area>0.05]
faces=[p for p in polys if freeF.contains(p.representative_point())]
LABELS=[]
for p in faces:
    best=None; ba=0.0
    for (u,t,piece) in PIECES:
        a=p.intersection(piece).area
        if a>ba: ba=a; best=(u,t)
    if best is not None and ba>0.5*p.area:
        u,t=best
        lab(p.representative_point(),t,u)
    else:
        lab(p.representative_point(),'corridor')

# ---- snap doors to nearest wall centreline ----
def snap(pt):
    x,y=_xy(pt); best=None; bd=1e9
    for w in WALLS:
        ls=LineString(w['path'])
        q=ls.interpolate(ls.project(Point(x,y)))
        d=q.distance(Point(x,y))
        if d<bd: bd=d; best=(q.x,q.y)
    return best
DOORS=[{"at":[round(a,2),round(b,2)],"width":d["width"],"kind":d["kind"]} for d in DOORS for (a,b) in [snap(d['at'])]]

out={"facade":FAC,"walls":WALLS,"labels":LABELS,"doors":DOORS}
json.dump(out, open('/home/agent/work/dev/layout_draft.json','w'), indent=1)
print('walls',len(WALLS),'labels',len(LABELS),'doors',len(DOORS),'faces',len(faces))
