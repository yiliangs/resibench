import json, math
from shapely.geometry import Polygon, LineString, Point
from shapely import affinity
from shapely.ops import unary_union, polygonize
d=json.load(open('/home/agent/work/input.json'))
ANG=9.1
P=affinity.rotate(Polygon(d['outline']),ANG,origin=(0,0))
F=0.45
def hit_east(y):
    l=LineString([(12,y),(20,y)]).intersection(P.exterior)
    xs=[g.x for g in getattr(l,'geoms',[l])]
    return min(xs)
def hit_west(y):
    l=LineString([(-3,y),(4,y)]).intersection(P.exterior)
    xs=[g.x for g in getattr(l,'geoms',[l])]
    return max(xs)
E=lambda y: round(hit_east(y)-0.2,2)
W=lambda y: round(hit_west(y)+0.2,2)

walls=[];labels=[];doors=[]
def wall(path,t): walls.append({"path":[list(p) for p in path],"thickness":t})

# unit A template in A coords (y from south). mirror functions produce actual y
def unitA(u, fy, far_end_is_facade, shaft_wall_y=None):
    # fy maps template y -> real y
    def p(x,y): return (x, round(fy(y),3))
    ylo_far = 2.4 # far-end anchor (facade band or demising centre)
    # M|E wall
    wall([p(9.27,2.4 if far_end_is_facade else None or 2.4),p(9.27,6.93)],0.12) if far_end_is_facade else wall([(9.27,FARC),p(9.27,6.93)],0.12)
    wall([p(9.27,8.43),p(9.27,11.98)],0.12)
    # y=6.93 wall
    wall([p(5.41,6.93),(E(fy(6.93)),round(fy(6.93),3))],0.12)
    wall([p(10.86,6.93),p(10.86,11.98)],0.12)
    wall([p(6.93,8.43),p(9.27,8.43)],0.12)
    wall([p(6.93,8.43),p(6.93,13.335)],0.12)
    wall([p(6.93,10.9),p(9.27,10.9)],0.12)
    wall([p(5.41,10.67),p(6.93,10.67)],0.12)
    wall([p(5.41,9.55),p(5.41,13.335)],0.12)
    if far_end_is_facade:
        wall([p(5.41,2.4),p(5.41,6.93),p(5.41,9.55)],0)
    else:
        wall([(5.41,FARC),p(5.41,6.93),p(5.41,9.55)],0)
    wall([(W(fy(9.55)),round(fy(9.55),3)),p(5.41,9.55)],0.12)
    wall([p(0.95,6.15),p(1.36,6.15),p(1.36,9.15),p(0.95,9.15)],0.12)
    def L(x,y,t): labels.append({"at":list(p(x,y)),"type":t,"unit":u})
    L(3.2,5.0,"living"); L(0.4,7.6,"balcony"); L(7.3,4.8,"kitchen"); L(10.1,9.5,"corridor")
    L(11.3,4.8,"bedroom"); L(12.1,9.5,"bedroom"); L(3.2,11.4,"bedroom"); L(8.1,9.7,"bathroom")
    L(6.2,12.0,"bathroom"); L(8.1,12.1,"storeroom")
    def D(x,y,w,k="room"): doors.append({"at":list(p(x,y)),"width":w,"kind":k})
    D(9.9,11.98,1.0,"entrance"); D(10.1,6.93,0.9); D(10.86,8.0,0.9); D(5.41,10.1,0.9)
    D(5.41,12.0,0.9); D(8.0,8.43,0.9); D(9.27,11.42,0.88); D(1.36,7.6,0.9)

FARC=24.27
# A: fy identity
unitA(0, lambda y:y, True)
unitA(1, lambda y:26.67-y, False)
FARC=24.27
unitA(2, lambda y:48.54-(26.67-y), False)
unitA(3, lambda y:48.54-y, True)
# fix unit D (3): template facade y 2.4 -> 46.14 fine.
# demising walls
wall([(W(13.335),13.335),(9.27,13.335)],0.3)
wall([(W(35.205),35.205),(9.29,35.205)],0.3)
wall([(W(24.27),24.27),(E(24.27),24.27)],0.3)
# shaft walls
wall([(5.6,2.62),(7.75,2.62)],0.3)
wall([(5.6,45.88),(7.75,45.88)],0.3)
wall([(5.6,24.0),(7.75,24.0)],0.28)
wall([(5.6,24.5),(7.75,24.5)],0.28)
# stairs
wall([(E(11.98),11.98),(9.27,11.98),(9.27,14.69),(E(14.69),14.69)],0.2)
wall([(E(33.82),33.82),(9.29,33.82),(9.29,36.53),(E(36.53),36.53)],0.2)

out={"facade":F,"walls":walls,"labels":labels,"doors":doors}
json.dump(out,open('/home/agent/work/gen/rot.json','w'))
def R(pt):
    q=affinity.rotate(Point(pt),-ANG,origin=(0,0)); return [round(q.x,2),round(q.y,2)]
o2={"facade":F,
    "walls":[{"path":[R(p) for p in w["path"]],"thickness":w["thickness"]} for w in walls],
    "labels":[dict(l,at=R(l["at"])) for l in labels],
    "doors":[dict(x,at=R(x["at"])) for x in doors]}
json.dump(o2,open('/home/agent/work/layout.json','w'))
print(len(walls),len(labels),len(doors))
