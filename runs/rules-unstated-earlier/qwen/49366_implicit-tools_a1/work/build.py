import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union, polygonize
from shapely import affinity

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])

dx, dy = 15.26-9.44, 0-8.5
L = math.hypot(dx, dy)
d = (dx/L, dy/L)
e = (-d[1], d[0])
# uv -> xy :  x = e0*u + d0*v ; y = e1*u + d1*v
def xy(u, v):
    return (e[0]*u + d[0]*v, e[1]*u + d[1]*v)
def uv(x, y):
    return (e[0]*x + e[1]*y, d[0]*x + d[1]*y)

def core_poly(c):
    pg = c['polygon']
    if isinstance(pg, dict):
        return Polygon(pg['exterior'], pg['holes'])
    return Polygon(pg)
cores = [core_poly(c) for c in data['cores']]
coreU = unary_union(cores)

FAC = 0.3
facade_band = outline.difference(outline.buffer(-FAC, join_style=2))

def r2(p):
    return [round(p[0],2), round(p[1],2)]

EXT = 0.12
def extend(path):
    if len(path)!=2: return path
    (u0,v0),(u1,v1)=path
    du,dv=u1-u0,v1-v0
    L=math.hypot(du,dv)
    if L==0: return path
    du,dv=du/L,dv/L
    return [(u0-du*EXT,v0-dv*EXT),(u1+du*EXT,v1+dv*EXT)]

def build(walls_uv, labels_uv, doors_uv):
    walls=[]; labels=[]; doors=[]
    solids=[facade_band, coreU]
    zero_lines=[]
    for path,t in walls_uv:
        path=extend(path)
        pts=[xy(u,v) for u,v in path]
        walls.append({"path":[r2(p) for p in pts],"thickness":t})
        if t>0:
            solids.append(LineString(pts).buffer(t/2, cap_style=2, join_style=2))
        else:
            zero_lines.append(LineString(pts))
    for (u,v),typ,unit in labels_uv:
        p=xy(u,v)
        lab={"at":r2(p),"type":typ}
        if unit is not None: lab["unit"]=unit
        labels.append(lab)
    for (u,v),w,kind in doors_uv:
        p=xy(u,v)
        doors.append({"at":r2(p),"width":w,"kind":kind})
    solid=unary_union(solids)
    free=outline.difference(solid)
    # split free cells by zero-thickness separators
    lines=[free.boundary]+zero_lines
    cells=list(polygonize(unary_union(lines)))
    rooms=[c for c in cells if free.contains(c.representative_point())]
    return {"facade":FAC,"walls":walls,"labels":labels,"doors":doors}, rooms, solid

def report(rooms, labels):
    print('num room cells', len(rooms))
    tot={}
    matched=[]
    for lab in labels:
        pt=Point(lab['at'])
        hit=[c for c in rooms if c.contains(pt)]
        if not hit:
            print('LABEL NOT IN ANY ROOM', lab); continue
        c=hit[0]
        matched.append(c)
        print(f"  {lab['type']:10s} unit={lab.get('unit')} area={c.area:6.2f}")
        if lab.get('unit') is not None:
            tot[lab['unit']]=tot.get(lab['unit'],0)+c.area
    print('unit net totals', {k:round(v,2) for k,v in tot.items()})
    used=unary_union(matched).area
    allfree=unary_union(rooms).area
    print('unused area', round(allfree-used,2), 'total free', round(allfree,2))
    return rooms
