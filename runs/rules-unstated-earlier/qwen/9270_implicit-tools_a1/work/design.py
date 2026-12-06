import json, math
from shapely.geometry import Polygon, LineString, MultiLineString, Point, box, MultiPolygon
from shapely.ops import unary_union, polygonize, transform as sh_transform
from shapely import affinity
from analyze import INPUT, outline, cores, to_world, to_design, C, S, TX, TY

FACADE = 0.28

# ---- design in rotated (u,v) frame ----
# walls: (path_uv, thickness)
W = []
def wall(pts, t):
    W.append((pts, t))

# Unit 0 right demising (steps at v12.5)
wall([(7.0,0.0),(7.0,12.5),(6.8,12.5),(6.8,17.2)], 0.20)
# Unit 3 right demising / branch left
wall([(12.6,0.0),(12.6,12.5)], 0.20)
# Unit 1 / unit 2 left demising (u13.8), gap v7.3..9.9 for lobby connection
wall([(13.8,0.0),(13.8,7.3)], 0.20)
wall([(13.8,10.4),(13.8,17.2)], 0.20)
# main corridor top (cores demising)
wall([(6.8,13.7),(13.8,13.7)], 0.20)
# main corridor bottom (unit3 + unit0 notch); open u12.6..13.8 to branch
wall([(6.8,12.5),(12.6,12.5)], 0.20)
# lobby top (unit1) and bottom (unit2)
wall([(13.8,10.4),(20.4,10.4)], 0.20)
wall([(13.8,7.3),(20.4,7.3)], 0.20)

# ---- Unit 0 internal (right demising u7.0 below v12.5, u6.8 above) ----
wall([(0.0,5.0),(7.0,5.0)], 0.10)          # bedrooms | horiz hall
wall([(3.6,0.0),(3.6,5.0)], 0.10)          # bed1 | bed2
wall([(0.0,6.2),(4.0,6.2)], 0.10)          # living | horiz hall (left part)
wall([(5.2,6.2),(7.0,6.2)], 0.10)          # bath bottom | horiz hall
wall([(4.0,6.2),(4.0,17.2)], 0.10)         # living | spine/kitchen
wall([(5.2,6.2),(5.2,12.5)], 0.10)         # spine | bath/store
wall([(5.2,9.0),(7.0,9.0)], 0.10)          # bath | store
wall([(5.2,12.5),(6.8,12.5)], 0.10)        # store | upper hall
wall([(4.0,13.6),(6.8,13.6)], 0.10)        # upper hall | kitchen

# ---- Unit 3 internal ----
wall([(7.0,5.2),(9.2,5.2)], 0.0)           # living | kitchen open
wall([(10.0,0.0),(10.0,5.2)], 0.10)        # living | bedroom
wall([(9.2,5.2),(9.2,12.5)], 0.10)         # kitchen/store1 | hall
wall([(7.0,9.0),(9.2,9.0)], 0.10)          # kitchen | store1
wall([(9.2,5.2),(12.6,5.2)], 0.10)         # hall/store2 bottom | bedroom
wall([(11.2,5.2),(11.2,12.5)], 0.10)       # hall | store2/bath
wall([(11.2,8.0),(12.6,8.0)], 0.10)        # store2 | bath

# ---- Unit 1 internal ----
wall([(16.0,10.4),(16.0,14.4)], 0.10)       # hall/bath | living
wall([(13.8,12.0),(16.0,12.0)], 0.10)      # hall | bath
wall([(13.8,14.4),(16.0,14.4)], 0.10)      # bath | kitchen
wall([(16.0,14.4),(16.0,17.2)], 0.0)       # kitchen | living open

# ---- Unit 2 internal ----
wall([(16.0,2.8),(16.0,7.3)], 0.10)        # hall/bath | living
wall([(13.8,5.2),(16.0,5.2)], 0.10)        # hall | bath
wall([(13.8,2.8),(16.0,2.8)], 0.10)        # bath | kitchen
wall([(16.0,-0.3),(16.0,2.8)], 0.0)        # kitchen | living open

# labels (u,v,type,unit)
L = [
 (2.0,2.5,'bedroom',0),(5.3,2.5,'bedroom',0),
 (2.0,11.5,'living',0),(5.4,15.2,'kitchen',0),
 (6.0,7.6,'bathroom',0),(6.0,10.3,'storeroom',0),
 (4.6,9.0,'corridor',0),
 # unit3
 (8.5,2.6,'living',3),(11.3,2.6,'bedroom',3),(8.0,7.0,'kitchen',3),
 (10.2,9.0,'corridor',3),(11.9,10.2,'bathroom',3),(11.9,6.6,'storeroom',3),(8.0,10.7,'storeroom',3),
 # unit1
 (18.0,13.4,'living',1),(14.9,15.6,'kitchen',1),(14.9,13.2,'bathroom',1),(14.9,11.2,'corridor',1),
 # unit2
 (18.0,3.6,'living',2),(14.9,1.4,'kitchen',2),(14.9,4.0,'bathroom',2),(14.9,6.2,'corridor',2),
 # public corridor (single connected space: main band + branch + lobby)
 (9.5,13.1,'corridor',None),
]

# doors (u,v,width,kind)
D = [
 (6.8,13.1,1.0,'entrance'),   # unit0
 (9.8,12.5,1.0,'entrance'),   # unit3
 (14.9,10.4,1.0,'entrance'),   # unit1
 (14.9,7.3,1.0,'entrance'),   # unit2
 (9.2,13.7,1.0,'room'),       # stair
 (12.7,13.7,0.9,'room'),      # elevator
 # unit0 room doors
 (2.0,5.0,0.8,'room'),(5.3,5.0,0.8,'room'),
 (2.0,6.2,0.8,'room'),
 (5.2,7.6,0.8,'room'),(5.2,10.3,0.8,'room'),
 (5.4,13.6,0.8,'room'),(4.0,12.6,0.8,'room'),
 # unit3
 (9.6,5.2,0.8,'room'),        # living->hall
 (10.6,5.2,0.9,'room'),       # bedroom->hall
 (11.2,10.2,0.8,'room'),      # bath
 (11.2,6.6,0.8,'room'),       # store2
 (9.2,10.7,0.8,'room'),       # store1
 # unit1
 (16.0,11.2,0.8,'room'),      # living->hall
 (14.9,12.0,0.8,'room'),      # bath->hall
 # unit2
 (16.0,6.2,0.8,'room'),       # living->hall
 (14.9,5.2,0.8,'room'),       # bath->hall
]

def _extend(pts, e=0.06):
    if len(pts) < 2 or pts[0] == pts[-1]:
        return pts
    p = list(pts)
    dx, dy = p[1][0]-p[0][0], p[1][1]-p[0][1]; ln = math.hypot(dx, dy)
    p[0] = (p[0][0]-dx/ln*e, p[0][1]-dy/ln*e)
    dx, dy = p[-1][0]-p[-2][0], p[-1][1]-p[-2][1]; ln = math.hypot(dx, dy)
    p[-1] = (p[-1][0]+dx/ln*e, p[-1][1]+dy/ln*e)
    return p

def build():
    walls=[{'path':[[round(x,2),round(y,2)] for x,y in (to_world(u,v) for u,v in _extend(pts))],'thickness':t} for pts,t in W]
    labels=[]
    for u,v,ty,un in L:
        x,y=to_world(u,v); d={'at':[round(x,2),round(y,2)],'type':ty}
        if un is not None: d['unit']=un
        labels.append(d)
    doors=[{'at':[round(to_world(u,v)[0],2),round(to_world(u,v)[1],2)],'width':w,'kind':k} for u,v,w,k in D]
    return {'facade':FACADE,'walls':walls,'labels':labels,'doors':doors}

# ---------- checker ----------
def check(layout, verbose=True):
    fac=layout['facade']
    interior=outline.buffer(-fac, join_style=2)
    bands=[]; centerlines=[interior.exterior]
    for w in layout['walls']:
        ls=LineString(w['path']); centerlines.append(ls)
        if w['thickness']>0:
            bands.append(ls.buffer(w['thickness']/2, cap_style=2, join_style=2))
    core_union=unary_union(cores)
    for c in cores: centerlines.append(c.exterior)
    solid_bands=unary_union(bands)
    solid=unary_union(bands+[core_union])
    # door openings
    openings=[]
    for d in layout['doors']:
        p=Point(d['at']); best=None;bd=1e9
        for w in layout['walls']:
            ls=LineString(w['path']); dist=ls.distance(p)
            if dist<bd: bd=dist;best=w;bls=ls
        if best is None or bd>best['thickness']/2+0.06:
            if verbose: print('  DOOR not on wall:',d['at'],bd)
            continue
        # local direction
        coords=list(bls.coords); seg=None;sd=1e9
        for i in range(len(coords)-1):
            s=LineString([coords[i],coords[i+1]]); dd=s.distance(p)
            if dd<sd: sd=dd;seg=(coords[i],coords[i+1])
        dx=seg[1][0]-seg[0][0]; dy=seg[1][1]-seg[0][1]; ln=math.hypot(dx,dy); dx/=ln;dy/=ln
        t=best['thickness']+0.06; hw=d['width']/2
        cx,cy=d['at']
        # rectangle along (dx,dy), across (-dy,dx)
        pts=[(cx+dx*hw-dy*t/2, cy+dy*hw+dx*t/2),(cx+dx*hw+dy*t/2, cy+dy*hw-dx*t/2),
             (cx-dx*hw+dy*t/2, cy-dy*hw-dx*t/2),(cx-dx*hw-dy*t/2, cy-dy*hw+dx*t/2)]
        openings.append(Polygon(pts))
    solid_pass=solid.difference(unary_union(openings)) if openings else solid
    passable=interior.difference(solid_pass)
    comps=list(passable.geoms) if isinstance(passable,MultiPolygon) else [passable]
    def comp_of(pt):
        for i,c in enumerate(comps):
            if c.contains(pt) or c.distance(pt)<1e-6: return i
        return -1
    # area faces
    nodes=unary_union(centerlines)
    faces=list(polygonize(nodes))
    rooms=[]
    for f in faces:
        r=f.difference(solid_bands).difference(core_union)
        if r.is_empty or r.area<0.08: continue
        polys=list(r.geoms) if isinstance(r,MultiPolygon) else [r]
        for rp in polys:
            if rp.area<0.08: continue
            rooms.append(rp)
    # assign labels
    net={i:0.0 for i in range(INPUT['units'])}
    assigned=[]
    for lab in layout['labels']:
        pt=Point(lab['at']); found=None
        for rp in rooms:
            if rp.contains(pt): found=rp;break
        if found is None:
            if verbose: print('  LABEL finds no room:',lab); continue
        un=lab.get('unit')
        if un is not None: net[un]+=found.area
        ci=comp_of(pt)
        assigned.append((lab,found.area,ci,found))
    if verbose:
        print('NET AREAS:')
        for i in range(INPUT['units']):
            tgt=INPUT['programme'][i]['net_area']
            print(f'  unit {i}: {net[i]:6.2f}  target {tgt}  diff {net[i]-tgt:+.2f} ({100*(net[i]-tgt)/tgt:+.1f}%)')
        print('ROOMS:')
        for lab,a,ci,rp in assigned:
            fc=rp.buffer(0.03).intersection(interior.boundary).length
            print(f"  {str(lab.get('unit')):>4} {lab['type']:9} area={a:6.2f} comp={ci} facade={fc:5.2f} at={lab['at']}")
        # connectivity: public corridor comp
        pub=[ci for lab,a,ci,rp in assigned if lab['type']=='corridor' and lab.get('unit') is None]
        print('public corridor comps:',set(pub))
        # unused area
        used=unary_union([rp for lab,a,ci,rp in assigned])
        unused=interior.difference(solid).difference(used)
        print('unused floor area:',round(unused.area,2))
        print('num passable comps:',len(comps))
    return net, assigned, comps

if __name__=='__main__':
    lay=build()
    check(lay)
    json.dump(lay, open('/home/agent/work/layout.json','w'))
    print('wrote layout.json')
