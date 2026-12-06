import json
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union

outline_pts = [[1.26,2.94],[1.25,3.67],[1.25,3.76],[1.27,3.76],[1.23,7.16],[1.17,12.14],[1.17,12.16],[1.13,12.16],[1.12,12.97],[1.12,13.0],[1.09,13.01],[0.61,13.27],[0.03,13.59],[0.0,15.93],[0.5,15.94],[0.5,16.1],[1.33,16.11],[1.33,15.95],[1.89,15.95],[1.89,16.1],[15.18,16.25],[15.19,16.05],[15.31,5.89],[15.37,0.15],[15.05,0.14],[15.05,0.15],[2.09,0.0],[2.09,0.05],[0.09,0.03],[0.09,0.16],[0.2,0.16],[0.19,0.55],[0.17,2.33],[1.2,2.91]]
outline = Polygon(outline_pts)
print("plate area:", outline.area)

stair = Polygon([[7.4,10.18],[9.46,10.2],[9.49,7.52],[8.16,7.5],[7.99,7.5],[7.99,7.49],[7.44,7.48]])
elev = Polygon([[8.15,7.33],[9.49,7.35],[9.51,5.92],[8.17,5.9]])
cores = [stair, elev]
print("core areas:", stair.area, elev.area)

FAC = 0.3
interior = outline.buffer(-FAC, join_style=2)

def facade_end(p, d, inset=0.15):
    # ray from p outward along d; find last intersection with outline boundary
    ray = LineString([p, (p[0]+d[0]*40, p[1]+d[1]*40)])
    inter = ray.intersection(outline.exterior)
    pts = []
    if inter.is_empty:
        raise ValueError("no facade hit")
    if inter.geom_type == 'Point':
        pts = [inter]
    else:
        for g in inter.geoms:
            if g.geom_type == 'Point':
                pts.append(g)
            else:
                pts += [Point(c) for c in g.coords]
    q = max(pts, key=lambda pt: (pt.x-p[0])*d[0]+(pt.y-p[1])*d[1])
    return (round(q.x - d[0]*inset, 2), round(q.y - d[1]*inset, 2))

Y12 = 12.55  # north boundary of corridor lobby / south boundary of unit0 north block
Y48 = 4.3    # south boundary of public corridor / north boundary of unit1 south block

walls = []
def W(path, t):
    walls.append({"path": [[round(x,2), round(y,2)] for x,y in path], "thickness": t})

# x=6 demising: unit0 west strip | unit1 south (below 4.8) and public corridor (4.8..Y12)
W([(6.0, facade_end((6.0,6.0),(0,-1))[1]), (6.0, Y12)], 0.2)
# open plan living|kitchen unit0 north block
W([(6.0, Y12), (6.0, facade_end((6.0,14.0),(0,1))[1])], 0)
# unit0 north block south wall (west part, internal) and lobby north wall
W([(facade_end((4.0,Y12),(-1,0))[0], Y12), (6.0, Y12)], 0.1)
W([(6.0, Y12), (9.5, Y12)], 0.2)
# x=9.5 line: open kitchen|living below 4.8
W([(9.5, facade_end((9.5,2.0),(0,-1))[1]), (9.5, Y48)], 0)
# x=9.5 demising hugging core east edges
W([(9.5,Y48),(9.5,5.9),(9.51,5.92),(9.49,7.35),(9.49,7.52),(9.46,10.2),(9.5,10.2),(9.5, facade_end((9.5,14.0),(0,1))[1])], 0.2)
# corridor south wall over unit1
W([(6.0,Y48),(9.5,Y48)], 0.2)
# elevator walls
W([(8.17,5.9),(9.51,5.92)], 0.2)          # south face
W([(8.17,5.9),(8.15,7.33),(8.15,7.5)], 0.2)  # west face
W([(8.15,7.33),(9.49,7.35)], 0.2)         # north face
# staircase walls
W([(7.44,7.48),(9.49,7.52)], 0.2)         # south face
W([(7.44,7.48),(7.4,10.18)], 0.2)         # west face (door to corridor)
W([(7.4,10.18),(9.46,10.2),(9.5,10.2)], 0.2)  # north face
# unit0 internal
W([(facade_end((3.0,3.5),(-1,0))[0], 3.5), (6.0,3.5)], 0.1)
W([(4.7,3.5),(4.7,Y12)], 0.1)
W([(facade_end((3.0,7.2),(-1,0))[0], 7.2), (4.7,7.2)], 0.1)
W([(facade_end((3.0,9.4),(-1,0))[0], 9.4), (4.7,9.4)], 0.1)
# unit1 internal
W([(7.3, facade_end((7.3,2.0),(0,-1))[1]), (7.3,Y48)], 0)
W([(9.5,5.1),(facade_end((12.0,5.1),(1,0))[0], 5.1)], 0.1)
W([(10.7,5.1),(10.7,13.5)], 0.1)
W([(10.7,8.55),(facade_end((12.0,8.55),(1,0))[0], 8.55)], 0.1)
W([(10.7,12.05),(facade_end((12.0,12.05),(1,0))[0], 12.05)], 0.1)
W([(9.5,13.5),(facade_end((12.0,13.5),(1,0))[0], 13.5)], 0.1)

labels = [
    {"at":[3.0,1.9],"type":"bedroom","unit":0},
    {"at":[3.0,5.4],"type":"bedroom","unit":0},
    {"at":[3.0,8.3],"type":"bathroom","unit":0},
    {"at":[3.0,10.8],"type":"storeroom","unit":0},
    {"at":[5.3,8.0],"type":"corridor","unit":0},
    {"at":[3.0,14.0],"type":"living","unit":0},
    {"at":[7.7,14.0],"type":"kitchen","unit":0},
    {"at":[6.65,2.5],"type":"corridor","unit":1},
    {"at":[8.4,2.5],"type":"kitchen","unit":1},
    {"at":[12.3,2.7],"type":"living","unit":1},
    {"at":[10.1,9.0],"type":"corridor","unit":1},
    {"at":[12.8,6.8],"type":"bedroom","unit":1},
    {"at":[12.8,10.3],"type":"bedroom","unit":1},
    {"at":[12.8,12.8],"type":"bathroom","unit":1},
    {"at":[12.3,14.7],"type":"bedroom","unit":1},
    {"at":[6.7,9.0],"type":"corridor"},
]

doors = [
    {"at":[6.0,10.8],"width":1.0,"kind":"entrance"},
    {"at":[6.65,Y48],"width":1.0,"kind":"entrance"},
    {"at":[7.42,8.8],"width":1.0,"kind":"room"},
    {"at":[5.3,3.5],"width":0.8,"kind":"room"},
    {"at":[4.7,6.5],"width":0.8,"kind":"room"},
    {"at":[4.7,8.3],"width":0.8,"kind":"room"},
    {"at":[4.7,10.5],"width":0.8,"kind":"room"},
    {"at":[5.3,Y12],"width":0.9,"kind":"room"},
    {"at":[10.1,5.1],"width":0.9,"kind":"room"},
    {"at":[10.7,6.8],"width":0.8,"kind":"room"},
    {"at":[10.7,10.3],"width":0.8,"kind":"room"},
    {"at":[10.7,12.8],"width":0.8,"kind":"room"},
    {"at":[10.1,13.5],"width":0.8,"kind":"room"},
]

# ---- measure ----
solid = unary_union([LineString(w["path"]).buffer(w["thickness"]/2, cap_style=2, join_style=2)
                     for w in walls if w["thickness"]>0])
cuts = unary_union([LineString(w["path"]).buffer(0.001, cap_style=2)
                    for w in walls if w["thickness"]==0])
free = interior.difference(unary_union(cores)).difference(solid).difference(cuts)
polys = list(free.geoms) if free.geom_type=='MultiPolygon' else [free]
tot = {0:0.0, 1:0.0}
pub = 0.0
unl = []
for p in polys:
    lab = None
    for l in labels:
        if p.contains(Point(l["at"])):
            lab = l; break
    if lab is None:
        unl.append((round(p.area,3), tuple(round(c,2) for c in p.representative_point().coords[0])))
    else:
        if "unit" in lab:
            tot[lab["unit"]] += p.area
            print(f"unit{lab['unit']} {lab['type']:10s} {p.area:6.2f}")
        else:
            pub += p.area
            print(f"public    {lab['type']:10s} {p.area:6.2f}")
print("NET unit0:", round(tot[0],2), "target 81")
print("NET unit1:", round(tot[1],2), "target 94")
print("public corridor:", round(pub,2))
print("unlabeled:", unl)

# label clearance check
for l in labels:
    pt = Point(l["at"])
    if solid.distance(pt) < 0.05 or interior.distance(pt) > 0 or not interior.contains(pt):
        print("LABEL PROBLEM:", l)
# door on-wall check
for d in doors:
    pt = Point(d["at"])
    ok = any(LineString(w["path"]).distance(pt) < 0.02 and w["thickness"]>0 for w in walls)
    if not ok:
        print("DOOR PROBLEM:", d)

layout = {"facade": FAC, "walls": walls, "labels": labels, "doors": doors}
with open("/home/agent/work/layout.json","w") as f:
    json.dump(layout, f)
print("written")
