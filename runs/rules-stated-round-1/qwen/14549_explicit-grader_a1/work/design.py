import json
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union, split
from shapely import buffer

outline_pts = [[0.0,1.85],[0.0,19.31],[0.39,19.31],[4.38,19.3],[5.82,19.3],[6.12,19.31],[6.12,20.7],[5.94,20.7],[5.94,21.33],[6.26,21.33],[6.26,21.15],[12.29,21.15],[12.29,21.21],[12.5,21.21],[12.5,21.15],[18.53,21.15],[18.53,21.33],[18.85,21.33],[18.85,20.7],[18.68,20.7],[18.68,19.31],[24.84,19.31],[24.84,18.98],[24.83,18.98],[24.83,1.85],[24.66,1.85],[24.66,0.0],[0.18,0.0],[0.18,1.85]]
outline = Polygon(outline_pts)
cores = [Polygon([[12.54,10.8],[12.54,12.46],[14.14,12.46],[14.14,10.8]]),
         Polygon([[8.24,9.09],[8.24,10.52],[9.69,10.52],[9.69,13.68],[12.26,13.68],[12.26,10.8],[12.25,10.8],[12.25,10.53],[16.74,10.53],[16.74,9.09]])]
FACADE = 0.3

W = []
def wall(pts, t):
    W.append({"path": pts, "thickness": t})

# demising / corridor / core walls
wall([[7.0,0.0],[7.0,7.74]], 0.2)
wall([[17.65,0.0],[17.65,7.74]], 0.2)
wall([[1.5,7.74],[23.0,7.74]], 0.12)
wall([[1.5,7.74],[1.5,9.09]], 0.12)
wall([[0.0,9.09],[8.24,9.09]], 0.12)
wall([[16.74,9.09],[24.84,9.09]], 0.12)
wall([[23.0,7.74],[23.0,9.09]], 0.12)
wall([[8.24,9.09],[8.24,10.53]], 0.15)
wall([[8.24,10.53],[9.69,10.53]], 0.15)
wall([[9.69,10.53],[9.69,13.68]], 0.15)
wall([[9.69,13.68],[14.5,13.68]], 0.15)
wall([[14.5,13.68],[16.74,13.68]], 0.15)
wall([[16.74,9.09],[16.74,13.68]], 0.15)
wall([[14.5,13.68],[14.5,19.31]], 0.2)
wall([[6.12,19.31],[18.68,19.31]], 0.3)
wall([[12.45,19.31],[12.45,21.15]], 0.2)
# unit 0
wall([[3.6,0.0],[3.6,7.74]], 0.12)
wall([[0.0,4.6],[3.6,4.6]], 0.12)
wall([[0.0,2.6],[3.6,2.6]], 0.12)
wall([[2.2,0.0],[2.2,2.6]], 0.12)
# unit 4
wall([[21.0,0.0],[21.0,7.74]], 0.12)
wall([[21.0,4.6],[24.84,4.6]], 0.12)
wall([[21.0,2.6],[24.84,2.6]], 0.12)
wall([[22.5,0.0],[22.5,2.6]], 0.12)
# unit 2
wall([[7.0,4.3],[14.0,4.3]], 0.12)
wall([[11.3,0.0],[11.3,4.3]], 0.12)
wall([[14.0,0.0],[14.0,7.74]], 0.12)
wall([[7.0,5.5],[12.0,5.5]], 0.12)
wall([[10.0,5.5],[10.0,7.74]], 0.12)
wall([[12.0,5.5],[12.0,7.74]], 0.12)
# unit 3
wall([[3.0,9.09],[3.0,10.53]], 0.12)
wall([[6.5,9.09],[6.5,13.68]], 0.12)
wall([[5.0,10.53],[5.0,13.68]], 0.12)
wall([[0.0,10.53],[5.0,10.53]], 0.12)
wall([[6.5,10.53],[8.24,10.53]], 0.12)
wall([[6.5,11.9],[8.0,11.9]], 0.12)
wall([[8.0,10.53],[8.0,11.9]], 0.12)
wall([[0.0,13.68],[5.0,13.68]], 0.12)
wall([[6.5,13.68],[9.69,13.68]], 0.12)
wall([[0.0,14.8],[12.3,14.8]], 0.12)
wall([[12.3,13.68],[12.3,15.1]], 0.12)
wall([[12.3,15.1],[14.5,15.1]], 0.12)
wall([[6.0,14.8],[6.0,19.31]], 0.12)
wall([[10.0,14.8],[10.0,19.31]], 0.12)
# unit 1
wall([[19.0,13.68],[19.0,19.31]], 0.12)
wall([[16.74,13.68],[19.0,13.68]], 0.12)
wall([[19.0,13.68],[24.84,13.68]], 0.12)
wall([[18.4,9.09],[18.4,12.5]], 0.12)
wall([[18.4,10.5],[20.6,10.5]], 0.12)
wall([[20.6,9.09],[20.6,12.5]], 0.12)
wall([[18.4,12.5],[24.84,12.5]], 0.12)

labels = [
 {"at":[5.3,3.0],"type":"living","unit":0},
 {"at":[1.8,6.5],"type":"bedroom","unit":0},
 {"at":[1.3,1.4],"type":"kitchen","unit":0},
 {"at":[3.0,1.4],"type":"bathroom","unit":0},
 {"at":[1.8,3.6],"type":"corridor","unit":0},
 {"at":[19.2,3.0],"type":"living","unit":4},
 {"at":[22.8,6.5],"type":"bedroom","unit":4},
 {"at":[23.5,1.4],"type":"kitchen","unit":4},
 {"at":[21.7,1.4],"type":"bathroom","unit":4},
 {"at":[22.8,3.6],"type":"corridor","unit":4},
 {"at":[9.0,2.0],"type":"living","unit":2},
 {"at":[12.6,2.0],"type":"bedroom","unit":2},
 {"at":[15.8,3.0],"type":"bedroom","unit":2},
 {"at":[8.5,6.6],"type":"kitchen","unit":2},
 {"at":[11.0,6.6],"type":"bathroom","unit":2},
 {"at":[9.0,4.9],"type":"corridor","unit":2},
 {"at":[1.6,9.8],"type":"storeroom","unit":3},
 {"at":[4.5,9.8],"type":"corridor","unit":3},
 {"at":[2.5,12.0],"type":"bedroom","unit":3},
 {"at":[7.2,11.2],"type":"bathroom","unit":3},
 {"at":[8.8,12.5],"type":"kitchen","unit":3},
 {"at":[3.0,17.0],"type":"living","unit":3},
 {"at":[8.0,17.0],"type":"bedroom","unit":3},
 {"at":[11.5,17.5],"type":"bedroom","unit":3},
 {"at":[13.3,14.3],"type":"bathroom","unit":3},
 {"at":[7.4,9.8],"type":"storeroom","unit":3},
 {"at":[9.0,20.2],"type":"balcony","unit":3},
 {"at":[16.5,16.5],"type":"living","unit":1},
 {"at":[21.8,16.5],"type":"bedroom","unit":1},
 {"at":[17.5,11.0],"type":"corridor","unit":1},
 {"at":[19.5,11.5],"type":"kitchen","unit":1},
 {"at":[19.5,9.8],"type":"bathroom","unit":1},
 {"at":[22.5,10.8],"type":"bedroom","unit":1},
 {"at":[15.5,20.2],"type":"balcony","unit":1},
 {"at":[12.0,8.4],"type":"corridor"},
 {"at":[15.5,11.5],"type":"corridor"},
]

doors = [
 {"at":[5.3,7.74],"width":1.0,"kind":"entrance"},
 {"at":[13.0,7.74],"width":1.0,"kind":"entrance"},
 {"at":[19.2,7.74],"width":1.0,"kind":"entrance"},
 {"at":[4.0,9.09],"width":1.0,"kind":"entrance"},
 {"at":[16.74,13.1],"width":1.0,"kind":"entrance"},
 {"at":[3.6,3.6],"width":0.8,"kind":"room"},
 {"at":[2.0,4.6],"width":0.8,"kind":"room"},
 {"at":[1.3,2.6],"width":0.8,"kind":"room"},
 {"at":[3.0,2.6],"width":0.8,"kind":"room"},
 {"at":[21.0,3.6],"width":0.8,"kind":"room"},
 {"at":[22.7,4.6],"width":0.8,"kind":"room"},
 {"at":[23.5,2.6],"width":0.8,"kind":"room"},
 {"at":[21.7,2.6],"width":0.8,"kind":"room"},
 {"at":[9.0,4.3],"width":0.8,"kind":"room"},
 {"at":[12.6,4.3],"width":0.8,"kind":"room"},
 {"at":[14.0,4.9],"width":0.8,"kind":"room"},
 {"at":[8.5,5.5],"width":0.8,"kind":"room"},
 {"at":[11.0,5.5],"width":0.8,"kind":"room"},
 {"at":[3.0,9.8],"width":0.8,"kind":"room"},
 {"at":[6.5,9.8],"width":0.8,"kind":"room"},
 {"at":[5.0,12.0],"width":0.8,"kind":"room"},
 {"at":[6.5,11.2],"width":0.8,"kind":"room"},
 {"at":[6.5,12.9],"width":0.8,"kind":"room"},
 {"at":[3.0,14.8],"width":0.8,"kind":"room"},
 {"at":[1.2,14.8],"width":0.8,"kind":"room"},
 {"at":[4.0,10.53],"width":0.8,"kind":"room"},
 {"at":[8.0,14.8],"width":0.8,"kind":"room"},
 {"at":[11.0,14.8],"width":0.8,"kind":"room"},
 {"at":[12.3,14.2],"width":0.8,"kind":"room"},
 {"at":[8.0,19.31],"width":0.9,"kind":"room"},
 {"at":[18.4,9.8],"width":0.8,"kind":"room"},
 {"at":[18.4,11.5],"width":0.8,"kind":"room"},
 {"at":[22.5,12.5],"width":0.8,"kind":"room"},
 {"at":[18.7,13.68],"width":0.8,"kind":"room"},
 {"at":[19.0,16.0],"width":0.8,"kind":"room"},
 {"at":[21.0,13.68],"width":0.8,"kind":"room"},
 {"at":[16.5,19.31],"width":0.9,"kind":"room"},
]

layout = {"facade": FACADE, "walls": W, "labels": labels, "doors": doors}
with open("layout.json","w") as f:
    json.dump(layout, f)

# ---- simulate converter ----
facade_band = outline.difference(outline.buffer(-FACADE))
usable = outline.buffer(-FACADE)
for c in cores:
    usable = usable.difference(c)
wall_polys = []
for w in W:
    ls = LineString(w["path"])
    if w["thickness"] > 0:
        wp = ls.buffer(w["thickness"]/2, cap_style="flat", join_style="mitre")
        wall_polys.append(wp)
walls_u = unary_union(wall_polys)
spaces_geom = usable.difference(walls_u)
parts = list(spaces_geom.geoms) if spaces_geom.geom_type=="MultiPolygon" else [spaces_geom]
print("num parts:", len(parts))
lab_info = []
unlabeled = []
for p in parts:
    hit = None
    for l in labels:
        if p.contains(Point(l["at"])):
            hit = l; break
    if hit is None:
        unlabeled.append(p)
    else:
        lab_info.append((hit, p))
for l in labels:
    if not any(h is l for h,_ in lab_info):
        print("LABEL NOT MATCHED:", l)
print("unlabeled area:", sum(p.area for p in unlabeled))
for p in unlabeled:
    if p.area > 0.05:
        print("  unlabeled chunk", round(p.area,3), p.bounds)

targets = {0:46,1:79,2:73,3:102,4:47}
net = {u:0.0 for u in targets}
for h,p in lab_info:
    if "unit" in h and h["type"]!="balcony":
        net[h["unit"]] += p.area
for u in sorted(net):
    t = targets[u]
    print(f"unit {u}: net {net[u]:.2f} target {t} dev {100*(net[u]-t)/t:+.1f}%  ok={abs(net[u]-t)<=0.1*t}")
corr = sum(p.area for h,p in lab_info if "unit" not in h)
balc = sum(p.area for h,p in lab_info if h["type"]=="balcony")
print(f"corridor {corr:.2f} share {100*corr/outline.area:.2f}% (limit 8.7)")
print("balconies", round(balc,2))
covered = unary_union([p for _,p in lab_info] + [walls_u, facade_band] + cores)
print(f"coverage {100*covered.area/outline.area:.2f}%")
print("room areas:")
for h,p in sorted(lab_info, key=lambda x:(x[0].get("unit",-1), x[0]["type"])):
    print("  ", h.get("unit","pub"), h["type"], round(p.area,2), p.bounds)
