import json
from shapely.geometry import Polygon, LineString, Point, box, MultiPolygon
from shapely.ops import unary_union

DATA = json.load(open('/home/agent/work/input.json'))
OUT = Polygon(DATA['outline'])
CORES = [Polygon(c['polygon']) for c in DATA['cores']]
FACADE = 0.3

def clean(pts):
    pts = [[round(x,2), round(y,2)] for x,y in pts]
    out=[]
    for p in pts:
        if not out or p!=out[-1]:
            out.append(p)
    if len(out)>1 and out[0]==out[-1]: out.pop()
    return out

def ring_paths(geom, t=0.15):
    b = geom.buffer(0.08, join_style=2)
    polys = list(b.geoms) if isinstance(b, MultiPolygon) else [b]
    return [clean(p.exterior.coords[:-1]) for p in polys]

stair_elev = unary_union([CORES[4], CORES[5]])
south_shafts = unary_union([CORES[0], CORES[2], CORES[6]])
north_shafts = unary_union([CORES[1], CORES[3]])

def band(path, t):
    if t==0:
        return LineString(path)
    closed = path[0]==path[-1]
    if closed:
        p=Polygon(path)
        return p.buffer(t/2, join_style=2).difference(p.buffer(-t/2, join_style=2))
    return LineString(path).buffer(t/2, cap_style=2, join_style=2)

def core_walls():
    walls=[]
    for g in (stair_elev, south_shafts, north_shafts):
        for r in ring_paths(g):
            walls.append((r+[r[0]], 0.15))
    walls.append(([[10.64,9.9],[10.61,13.96]],0.14))   # stair-elevator gap
    walls.append(([[11.74,7.66],[11.74,8.25]],0.06))   # C-D gap
    walls.append(([[10.93,7.66],[10.93,8.24]],0.13))   # A-C gap
    walls.append(([[10.38,15.5],[10.38,16.3]],0.14))   # E-B gap + corridor jog
    return walls

def shell_walls(Wc=5.5, Ec=14.3, X1=8.6, X2=12.6, Y1=13.24, Y2=13.4):
    walls=[]
    walls.append(([[Wc,7.6],[10.45,7.6]],0.15))            # south wall, west of shaft A
    walls.append(([[10.45,8.33],[Ec,8.33]],0.15))          # south wall, east of shaft A
    walls.append(([[Wc,7.6],[Wc,16.3]],0.2))               # corridor west wall
    walls.append(([[Wc,16.3],[10.38,16.3]],0.15))          # north wall, west of shaft B
    walls.append(([[10.38,15.5],[max(Ec,X2),15.5]],0.15))  # north wall, east of shaft B
    walls.append(([[Ec,8.33],[Ec,15.5]],0.2))              # corridor east wall
    walls.append(([[X1,0.2],[X1,7.6]],0.2))                # unit0/unit1
    walls.append(([[0.2,Y1],[Wc,Y1]],0.2))                 # unit0/unit2
    walls.append(([[Ec,Y2],[21.1,Y2]],0.2))                # unit1/unit3
    walls.append(([[X2,15.5],[X2,23.7]],0.2))              # unit2/unit3
    return walls

def faces(walls):
    interior = OUT.buffer(-FACADE, join_style=2)
    bands = unary_union([band(p,t) for p,t in walls if t>0] + CORES)
    return interior.difference(bands)

def measure(Wc=5.5,Ec=14.3,X1=8.6,X2=12.6,Y1=13.24,Y2=13.4, verbose=False):
    w = core_walls()+shell_walls(Wc,Ec,X1,X2,Y1,Y2)
    f = faces(w)
    corr = box(Wc,7.6,Ec,16.3)
    regs = {'corridor':corr,
            'unit0':box(0,0,X1,7.6).union(box(0,7.6,Wc,Y1)).difference(corr),
            'unit1':box(X1,0,21.4,7.6).union(box(10.45,7.6,21.4,8.33)).union(box(Ec,8.33,21.4,Y2)).difference(corr),
            'unit2':box(0,Y1,Wc,24).union(box(0,16.3,X2,24)).union(box(10.38,15.5,X2,16.3)).difference(corr),
            'unit3':box(X2,15.5,21.4,24).union(box(Ec,Y2,21.4,15.5)).difference(corr)}
    polys = list(f.geoms) if isinstance(f,MultiPolygon) else [f]
    tot={}; un=[]
    for p in polys:
        c=p.representative_point()
        for name,r in regs.items():
            if r.contains(c):
                tot[name]=tot.get(name,0)+p.area
                break
        else:
            un.append(p)
    if verbose:
        for p in sorted(un,key=lambda q:-q.area):
            if p.area>0.005: print('UNASSIGNED', round(p.area,3), [round(v,2) for v in p.bounds])
    return tot, un, polys

if __name__=='__main__':
    import sys
    args=[float(a) for a in sys.argv[1:]]
    tot,un,polys = measure(*args, verbose=True)
    print({k:round(v,2) for k,v in tot.items()})
    print('unassigned total', round(sum(p.area for p in un),3))
