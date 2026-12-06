import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon, GeometryCollection
from shapely.ops import split, unary_union, polygonize
import shapely.affinity as aff
from shapely.validation import make_valid

DEG=25.0
data=json.load(open('/home/agent/work/input.json'))
OUTLINE=Polygon(data['outline'])
CORES=[Polygon(c['polygon']) for c in data['cores']]
def tf(g): return aff.rotate(g,-DEG,origin=(0,0))
def tw(g): return aff.rotate(g,DEG,origin=(0,0))
INNER_F=OUTLINE.buffer(-0.3)
INNER=tf(INNER_F)
CORES_F=[tf(c) for c in CORES]

def frame_wall(pts):
    return pts

def build(walls_f, labels_f, doors_f, facade=0.3, verbose=True):
    # walls_f: list of (path_in_frame, thickness)
    inner=OUTLINE.buffer(-facade)
    innerF=tf(inner)
    clipF=tf(OUTLINE.buffer(-facade/2.0))   # draw walls to facade centreline
    wallpolys=[]
    worldwalls=[]
    for path,th in walls_f:
        ln=LineString(path)
        lnF=ln  # already frame
        clipped=lnF.intersection(clipF)
        if clipped.is_empty: continue
        segs=[]
        if clipped.geom_type=='LineString': segs=[clipped]
        elif clipped.geom_type=='MultiLineString': segs=list(clipped.geoms)
        else:
            for g in clipped.geoms:
                if g.geom_type=='LineString': segs.append(g)
        for s in segs:
            if s.length<0.02: continue
            wpts=[(round(x,2),round(y,2)) for x,y in tw(s).coords]
            worldwalls.append({'path':wpts,'thickness':th})
            if th>0:
                wallpolys.append(s.buffer(th/2.0,cap_style=2))
            else:
                wallpolys.append(s.buffer(0.002,cap_style=2))
    # spaces
    barriers=unary_union([make_valid(wp) for wp in wallpolys]+[make_valid(c) for c in CORES_F])
    spaces=make_valid(innerF).difference(barriers)
    spaces=make_valid(spaces)
    comps=[]
    if spaces.geom_type=='Polygon': comps=[spaces]
    else:
        for g in spaces.geoms:
            if g.geom_type=='Polygon' and g.area>0.05: comps.append(g)
    # assign labels
    unit_area={}
    roomcount={}
    label_info=[]
    for lab in labels_f:
        p=Point(lab['at'])
        found=None
        for c in comps:
            if c.contains(p) or c.buffer(0.02).contains(p):
                found=c;break
        if found is None:
            label_info.append((lab,'NO CELL'));continue
        u=lab.get('unit')
        label_info.append((lab,round(found.area,2)))
        if u is not None:
            unit_area[u]=unit_area.get(u,0)+found.area
            roomcount.setdefault(u,[]).append(lab['type'])
    # coverage
    covered=unary_union(wallpolys+[innerF.intersection(c) for c in CORES_F])
    # coverage = outline - unused ; unused = inner not in any labeled cell
    labeled=unary_union([c for c in comps if any((c.contains(Point(l['at'])) or c.buffer(0.02).contains(Point(l['at']))) for l in labels_f)])
    wallunion=unary_union([make_valid(wp) for wp in wallpolys])
    unused=make_valid(innerF).difference(labeled).difference(unary_union([make_valid(c) for c in CORES_F])).difference(wallunion)
    unused=make_valid(unused)
    coverage=(OUTLINE.area-unused.area)/OUTLINE.area
    if verbose:
        print('unit areas:',{k:round(v,2) for k,v in unit_area.items()})
        for u,ts in roomcount.items():
            rc=sum(1 for t in ts if t in('living','bedroom','dining'))+0.5*sum(1 for t in ts if t=='kitchen')
            print('unit',u,'rooms=',rc,'types=',ts)
        print('unused area',round(unused.area,2),'coverage',round(coverage*100,2),'%')
        print('labels:')
        for l,a in label_info: print('  ',l,a)
    return worldwalls,unit_area,coverage,unused,comps

if __name__=='__main__':
    pass
