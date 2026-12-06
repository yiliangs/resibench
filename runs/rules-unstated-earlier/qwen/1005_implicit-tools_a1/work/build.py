import json, math
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from geom import OUTLINE, CORES, CORE_U, DATA
from render import render

FAC = 0.35

def off(pts, d, side):
    ls = LineString(pts)
    o = ls.parallel_offset(d, side=side, join_style=2, mitre_limit=5)
    c = list(o.coords)
    if side == 'right':
        c = c[::-1]
    return [[round(x,2), round(y,2)] for x, y in c]

def W(path, t):
    return {"path": [[round(x,2), round(y,2)] for x,y in path], "thickness": t}

walls = []
labels = []
doors = []

# ---- core-adjacent walls (centred on core edges) ----
w1 = [(10.25,9.58),(17.35,7.34)]                              # landing south
walls.append(W(w1, 0.2))
we = [(17.20,7.39),(17.67,8.89),(15.34,9.63),(15.02,9.72),(16.77,15.25),(16.85,15.50)]
walls.append(W(we, 0.2))                                       # unit1 west along stair
w8 = [(12.95,11.72),(13.0,11.88),(14.31,16.03),(14.42,16.35)]
walls.append(W(w8, 0.2))                                       # unit0 east along strip
wce = [(10.39,9.54),(10.77,10.74),(10.91,11.05),(11.33,12.40),(11.42,12.78)]
walls.append(W(wce, 0.15))                                     # corridor east core wall
walls.append(W([(12.46,10.55),(12.84,11.95),(13.05,12.6),(13.2,13.15)], 0.34))           # fill elev-east/stair gap
walls.append(W([(10.84,10.90),(12.36,10.42)], 0.34))           # fill elev-south/stair gap
w7 = [(11.33,12.40),(12.30,12.10),(12.34,12.50),(12.47,12.90),(12.36,13.11),(12.43,13.33),(13.00,13.16),(13.42,13.20)]
walls.append(W(w7, 0.15))                                      # unit0 core wall elev-north+shafts

# ---- demising walls ----
Y02 = 10.95
XCOR = 9.45
YCOR_N = 12.70
X21 = 17.35
walls.append(W([(0.50, Y02),(XCOR, Y02)], 0.2))                # W4 unit0/unit2
walls.append(W([(XCOR, 8.21),(XCOR, YCOR_N)], 0.2))            # W5 corridor west
walls.append(W([(XCOR, YCOR_N),(11.50, YCOR_N)], 0.2))         # W6 corridor north
walls.append(W([(9.45, 8.26),(17.35, 5.76)], 0.2))             # W1b hall south
walls.append(W([(X21, 7.34),(X21, 1.85)], 0.2))                # W3 unit2/unit1 + hall east end

# ---- interior walls ----
INT = 0.12
# Unit 0 (2.5 Zi): bedroom west, bath south-central, hall, kitchen east, living north
walls.append(W([(7.0,10.95),(7.0,14.3)], INT))                 # bedroom east
walls.append(W([(7.0,12.8),(9.45,12.8)], INT))                  # bath north
walls.append(W([(10.6,12.8),(10.6,14.3)], 0))                  # hall/kitchen open
walls.append(W([(3.0,14.3),(10.6,14.3)], INT))                # living south
walls.append(W([(10.6,14.3),(13.76,14.3)], 0))                 # kitchen open to living
# Unit 2 (3.5 Zi): 2 beds west, bath north-central, kitchen central, dining+living south
walls.append(W([(6.0,5.0),(6.0,10.95)], INT))                  # west block east
walls.append(W([(0.7,8.2),(6.0,8.2)], INT))                    # bed1/bed2
walls.append(W([(6.0,5.7),(11.0,5.7)], 0))                    # kitchen open to dining
walls.append(W([(11.0,5.7),(17.25,5.7)], 0))                   # living north (open entry)
walls.append(W([(11.0,2.16),(11.0,5.7)], 0))                   # living/dining open
walls.append(W([(11.0,5.7),(11.0,7.7)], INT))                  # kitchen east
walls.append(W([(7.0,8.21),(7.0,10.95)], INT))                 # bath west / hall strip
walls.append(W([(7.0,8.21),(9.45,8.21)], INT))                  # bath south
# Unit 1 (4.5 Zi): 3 beds north band, kitchen+hall west, bath, living east/south
walls.append(W([(15.0,9.9),(25.0,7.53)], INT))                 # bedroom band south
walls.append(W([(19.8,8.76),(20.9,13.3)], INT))                # bed divider 1
walls.append(W([(22.6,8.1),(23.7,12.6)], INT))                 # bed divider 2
walls.append(W([(19.5,5.9),(19.5,8.83)], INT))                  # hall/kitchen divider
walls.append(W([(17.35,5.9),(22.0,5.9)], INT))                 # hall+kitchen south
walls.append(W([(22.0,5.9),(22.0,8.24)], 0))                    # kitchen/living open
walls.append(W([(19.5,4.0),(19.5,5.9)], INT))                  # bath east
walls.append(W([(17.35,4.0),(19.5,4.0)], INT))                 # bath south

# ---- doors ----
doors.append({"at":[10.58,10.14], "width":1.0, "kind":"room"})       # corridor<->landing
doors.append({"at":[16.0,6.19], "width":1.0, "kind":"entrance"})     # unit2 entrance
doors.append({"at":[17.35,6.55], "width":1.0, "kind":"entrance"})    # unit1 entrance
doors.append({"at":[10.20,12.70], "width":1.0, "kind":"entrance"})   # unit0 entrance
# unit0 room doors
doors.append({"at":[7.0,13.6], "width":0.85, "kind":"room"})         # bedroom
doors.append({"at":[8.2,12.8], "width":0.8, "kind":"room"})          # bath
doors.append({"at":[9.0,14.3], "width":0.9, "kind":"room"})          # living
# unit2 room doors
doors.append({"at":[6.0,9.5], "width":0.85, "kind":"room"})          # bed1
doors.append({"at":[6.0,6.5], "width":0.85, "kind":"room"})          # bed2
doors.append({"at":[7.0,9.5], "width":0.8, "kind":"room"})           # bath
doors.append({"at":[11.0,6.7], "width":0.9, "kind":"room"})          # kitchen
# unit1 room doors
doors.append({"at":[18.5,9.07], "width":0.85, "kind":"room"})        # bed west
doors.append({"at":[21.2,8.42], "width":0.85, "kind":"room"})        # bed mid
doors.append({"at":[24.0,7.77], "width":0.85, "kind":"room"})        # bed east
doors.append({"at":[19.5,7.0], "width":0.9, "kind":"room"})          # kitchen
doors.append({"at":[18.5,5.9], "width":0.8, "kind":"room"})          # bath

# ---- labels ----
labels.append({"at":[4.5,16.0], "type":"living", "unit":0})
labels.append({"at":[4.0,12.7], "type":"bedroom", "unit":0})
labels.append({"at":[8.2,11.9], "type":"bathroom", "unit":0})
labels.append({"at":[9.0,13.5], "type":"corridor", "unit":0})
labels.append({"at":[12.3,13.5], "type":"kitchen", "unit":0})
labels.append({"at":[3.0,9.5], "type":"bedroom", "unit":2})
labels.append({"at":[3.5,7.0], "type":"bedroom", "unit":2})
labels.append({"at":[14.0,4.0], "type":"living", "unit":2})
labels.append({"at":[10.0,4.5], "type":"dining", "unit":2})
labels.append({"at":[8.5,7.0], "type":"kitchen", "unit":2})
labels.append({"at":[8.2,9.5], "type":"bathroom", "unit":2})
labels.append({"at":[23.0,4.5], "type":"living", "unit":1})
labels.append({"at":[18.5,10.5], "type":"bedroom", "unit":1})
labels.append({"at":[21.2,10.0], "type":"bedroom", "unit":1})
labels.append({"at":[24.5,9.5], "type":"bedroom", "unit":1})
labels.append({"at":[20.7,7.0], "type":"kitchen", "unit":1})
labels.append({"at":[18.3,6.7], "type":"corridor", "unit":1})
labels.append({"at":[18.5,5.0], "type":"bathroom", "unit":1})
labels.append({"at":[15.0,6.2], "type":"corridor", "unit":2})
labels.append({"at":[10.2,11.5], "type":"corridor"})

layout = {"facade": FAC, "walls": walls, "labels": labels, "doors": doors}

if __name__ == "__main__":
    labs, polys = render(layout, "zones.png")
    for lab, g in labs:
        print(lab["type"], lab.get("unit"), round(g.area,2) if g else "MISS")
    print("polys:", len(polys))
    for g in sorted(polys, key=lambda p:-p.area):
        print("  ", round(g.area,2), [round(v,1) for v in g.bounds])
    json.dump(layout, open("layout.json","w"))
