import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union, split

inp = json.load(open('/home/agent/work/input.json'))
outline = Polygon(inp['outline'])
FAC = 0.43
interior = outline.buffer(-FAC)
cores = [Polygon(c['polygon']) for c in inp['cores']]

W = []
def w(path, t): W.append((path, t))
T = 0.15
D = 0.3

w([(9.6,2.0),(9.6,10.02),(9.95,10.07)], D)
w([(9.95,10.07),(9.77,12.09),(9.48,15.41),(10.55,15.5),(10.56,15.49),(11.55,16.68)], D)
w([(11.55,16.68),(11.83,16.59)], D)
w([(12.45,10.27),(12.44,10.4),(12.02,15.23),(12.02,15.25),(12.03,15.25),(12.54,15.85)], D)
w([(12.54,15.85),(12.56,15.98)], D)
w([(12.72,10.43),(12.6,11.82)], D)
w([(12.6,11.82),(14.13,11.95)], D)
w([(14.13,11.95),(14.25,10.56)], D)
w([(12.45,10.27),(12.72,10.43)], D)
w([(12.32,11.82),(12.6,11.82)], D)
w([(9.6,8.9),(14.5,8.9)], D)
w([(14.5,8.9),(14.5,10.56),(14.25,10.56)], D)
w([(9.95,10.07),(12.45,10.27)], D)
w([(12.72,10.43),(14.25,10.56)], D)

# unit 0
w([(0.0,6.8),(9.6,6.8)], T)
w([(5.0,2.9),(5.0,6.8)], T)
w([(8.1,2.9),(8.1,6.8)], T)
w([(5.2,6.8),(5.2,10.0)], T)
w([(5.2,10.0),(8.0,10.0)], T)
w([(8.0,10.0),(8.0,16.2)], T)
w([(5.2,12.3),(8.0,12.3)], T)
w([(5.2,14.6),(8.0,14.6)], T)
w([(5.2,12.3),(5.2,16.2)], T)
w([(0.0,16.2),(11.6,16.2)], T)
w([(6.0,16.2),(6.0,19.5)], T)
w([(0.0,10.0),(5.2,10.0)], 0.0)

# unit 1
w([(12.0,1.0),(12.0,5.4)], T)
w([(9.6,5.4),(14.5,5.4)], T)
w([(9.6,6.4),(12.0,6.4)], T)
w([(12.0,6.4),(12.0,7.7)], T)
w([(9.6,7.7),(12.0,7.7)], T)
w([(14.5,0.0),(14.5,10.0)], T)
w([(14.5,6.6),(21.4,6.6)], 0.0)
w([(14.5,10.0),(20.7,10.0)], 0.0)
w([(15.6,11.2),(15.6,17.6)], T)
w([(18.0,11.2),(18.0,17.6)], T)
w([(15.6,11.2),(20.5,11.2)], T)
w([(14.3,11.95),(14.3,17.6)], T)
w([(14.13,11.95),(14.3,11.95)], T)
w([(12.0,14.4),(14.3,14.4)], T)
w([(14.5,1.9),(16.9,1.9)], T)
w([(14.5,3.2),(21.4,3.2)], T)

labels = [
 ((3.3,4.9),'bedroom',0),
 ((6.0,4.9),'bedroom',0),
 ((3.0,18.0),'bedroom',0),
 ((2.8,13.0),'living',0),
 ((2.6,8.4),'dining',0),
 ((8.8,18.0),'kitchen',0),
 ((6.5,13.4),'bathroom',0),
 ((8.6,4.9),'bathroom',0),
 ((6.5,15.7),'storeroom',0),
 ((8.8,11.5),'corridor',0),
 ((10.8,3.5),'kitchen',1),
 ((13.2,3.8),'bedroom',1),
 ((16.8,14.0),'bedroom',1),
 ((19.2,14.0),'bedroom',1),
 ((17.5,5.2),'living',1),
 ((17.5,8.5),'dining',1),
 ((10.5,7.0),'bathroom',1),
 ((13.2,13.0),'bathroom',1),
 ((13.2,15.5),'storeroom',1),
 ((13.0,8.3),'corridor',1),
 ((17.0,10.6),'corridor',1),
 ((11.0,9.4),'corridor',None),
]
doors = [
 ((9.6,9.45),1.0,'entrance'),
 ((12.0,8.9),1.0,'entrance'),
 ((11.2,10.17),0.9,'room'),
 ((13.5,10.5),0.9,'room'),
 ((3.3,6.8),0.8,'room'),
 ((6.0,6.8),0.8,'room'),
 ((8.6,6.8),0.8,'room'),
 ((5.2,8.0),0.8,'room'),
 ((6.5,10.0),0.8,'room'),
 ((3.0,16.2),0.8,'room'),
 ((8.8,16.2),0.8,'room'),
 ((8.0,13.4),0.8,'room'),
 ((8.0,15.7),0.8,'room'),
 ((10.8,5.4),0.8,'room'),
 ((13.2,5.4),0.8,'room'),
 ((12.0,7.0),0.8,'room'),
 ((14.5,8.3),0.8,'room'),
 ((16.8,11.2),0.8,'room'),
 ((19.2,11.2),0.8,'room'),
 ((14.3,13.2),0.8,'room'),
 ((14.3,15.5),0.8,'room'),
]

def clip_line(path):
    return LineString(path).intersection(outline)

wall_polys=[]; zero_lines=[]; clipped=[]
for path,t in W:
    ln=clip_line(path); clipped.append((ln,t))
    if t>0: wall_polys.append(ln.buffer(t/2,cap_style=2,join_style=2))
    else: zero_lines.append(ln)
block=unary_union(wall_polys+cores)
base=interior.difference(block)
pieces=[base]
for ln in zero_lines:
    nxt=[]
    for p in pieces:
        if p.intersects(ln):
            try: nxt.extend(split(p,ln).geoms)
            except Exception: nxt.append(p)
        else: nxt.append(p)
    pieces=nxt
spaces=[]
for p in pieces:
    if p.area<0.05: continue
    if isinstance(p,MultiPolygon): spaces.extend([g for g in p.geoms if g.area>=0.05])
    else: spaces.append(p)

def space_at(pt):
    q=Point(pt)
    for i,s in enumerate(spaces):
        if s.contains(q): return i
    return None

if __name__=='__main__':
    print("num spaces:",len(spaces))
    unit_area={0:0.0,1:0.0}; unlabeled=[]
    for i,s in enumerate(spaces):
        lab=None
        for (pt,typ,u) in labels:
            if s.contains(Point(pt)): lab=(typ,u); break
        if lab is None: unlabeled.append((i,round(s.area,2),(round(s.centroid.x,2),round(s.centroid.y,2))))
        else:
            typ,u=lab
            if u is not None: unit_area[u]+=s.area
            print(f"space {i}: {typ} unit={u} area={s.area:.2f}")
    print("UNLABELED:",unlabeled)
    print("UNIT NET:",{k:round(v,2) for k,v in unit_area.items()},"targets 118/114")
    print("DOORS:")
    for (pt,wd,kind) in doors:
        q=Point(pt); onwall=None
        for k,(ln,t) in enumerate(clipped):
            if t>0 and ln.distance(q)<t/2+0.01: onwall=k; break
        sides=set()
        if onwall is not None:
            ln=clipped[onwall][0]; d=ln.project(q)
            p1=ln.interpolate(max(0,d-0.05)); p2=ln.interpolate(min(ln.length,d+0.05))
            dx=p2.x-p1.x; dy=p2.y-p1.y; L=math.hypot(dx,dy) or 1
            nx,ny=-dy/L,dx/L; off=clipped[onwall][1]/2+0.06
            for sgn in (1,-1): sides.add(space_at((pt[0]+nx*off*sgn,pt[1]+ny*off*sgn)))
        print(f"  {pt} {kind} wall={onwall} sides={sides}")
    print("BAD LABELS:",[ (pt,typ,u) for (pt,typ,u) in labels if not (interior.contains(Point(pt)) and not block.contains(Point(pt)))])