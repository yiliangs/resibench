import json, math
from shapely.geometry import Polygon, Point, LineString, MultiPolygon
from shapely.ops import unary_union, split
from shapely import affinity

DATA = json.load(open('/home/agent/work/input.json'))
ang = math.atan2(12.13, 4.2)
C, S = math.cos(ang), math.sin(ang)
def to_uv(p):
    x,y=p; return (C*x+S*y, -S*x+C*y)
def to_xy(p):
    u,v=p; return (C*u-S*v, S*u+C*v)

OUT = Polygon([to_uv(p) for p in DATA['outline']])
CORES = [Polygon([to_uv(p) for p in c['polygon']]) for c in DATA['cores']]
CORE_U = unary_union(CORES)

def wall_poly(path, t):
    if t<=0:
        return LineString(path).buffer(0.0001, cap_style=2)
    return LineString(path).buffer(t/2.0, cap_style=2, join_style=2)

def compute(facade, walls, labels, verbose=True):
    inner = OUT.buffer(-facade)
    wpolys=[wall_poly(w['path'], w['thickness']) for w in walls]
    wu = unary_union(wpolys) if wpolys else Polygon()
    free = inner.difference(wu).difference(CORE_U)
    # collect components
    comps=[]
    if free.geom_type=='Polygon': comps=[free]
    else: comps=list(free.geoms)
    # assign labels
    res=[]
    used=set()
    for lab in labels:
        pt=Point(lab['at'])
        found=None
        for i,c in enumerate(comps):
            if c.contains(pt):
                found=i; break
        if found is None:
            # nearest
            d=[(c.distance(pt),i) for i,c in enumerate(comps)]
            d.sort(); found=d[0][1]
            if verbose: print('  WARN label not inside, snapped', lab, 'dist %.3f'%d[0][0])
        used.add(found)
        res.append((lab, comps[found].area, found))
    seen={}
    for lab,area,idx in res:
        if idx in seen and verbose:
            print('  MERGED rooms share component:', seen[idx], lab['type'], lab.get('unit'))
        seen[idx]=lab['type']
    unused=[c.area for i,c in enumerate(comps) if i not in used]
    if verbose:
        for i,c in enumerate(comps):
            if i not in used and c.area>0.05:
                print('  UNUSED comp area %.2f bounds %s centroid %s'%(c.area, tuple(round(b,2) for b in c.bounds), (round(c.centroid.x,2),round(c.centroid.y,2))))
    covered = sum(comps[i].area for i in used)
    cov_frac = 1.0 - sum(unused)/OUT.area
    if verbose:
        print('facade %.2f  plate %.2f'%(facade, OUT.area))
        print('unused comps:', ['%.2f'%a for a in unused], 'sum %.2f'%sum(unused))
        print('coverage %.4f'%cov_frac)
        nets={}
        for lab,area,idx in res:
            u=lab.get('unit','public')
            print('  %-10s unit=%s area=%.2f  at=%s'%(lab['type'],u,area,lab['at']))
            if isinstance(u,int) and lab['type']!='balcony':
                nets[u]=nets.get(u,0)+area
        print('NETS:', {k:round(v,2) for k,v in sorted(nets.items())})
    return res, unused, cov_frac

if __name__=='__main__':
    # measure unit2 subparts: east-middle / NE / extension
    facade=0.35
    walls=[
        {'path':[[6.96,-15.3],[21.25,-15.3]],'thickness':0.2},
        {'path':[[13.44,-15.3],[13.44,-6.6]],'thickness':0.2},
        {'path':[[15.30,-15.3],[15.30,-6.6]],'thickness':0.2},
        {'path':[[6.96,-6.6],[26.9,-6.6]],'thickness':0.2},
        {'path':[[13.44,-6.6],[13.44,3.1]],'thickness':0.2},
        {'path':[[21.25,-7.6],[21.25,2.8]],'thickness':0.2},  # extension split
        {'path':[[15.30,-6.6],[15.30,1.5]],'thickness':0.2},  # NE sub split
    ]
    labels=[
        {'at':[10.0,-18.0],'type':'living','unit':0},
        {'at':[14.37,-11.0],'type':'corridor'},
        {'at':[9.5,-11.0],'type':'living','unit':1},
        {'at':[9.5,-2.0],'type':'living','unit':1},
        {'at':[18.0,-11.0],'type':'bedroom','unit':2},   # east middle
        {'at':[14.2,-2.0],'type':'bedroom','unit':2},    # NE west (13.44-15.30)
        {'at':[18.0,-2.0],'type':'bedroom','unit':2},    # NE east (15.30-21.25)
        {'at':[24.0,-2.0],'type':'bedroom','unit':2},    # extension
    ]
    compute(facade,walls,labels)
