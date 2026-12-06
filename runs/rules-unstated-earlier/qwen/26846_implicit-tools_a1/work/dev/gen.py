import json
from frame import to_world

F = 0.25
walls = []; labels = []; doors = []
def W(path, t): walls.append({"path": path, "thickness": t})
def L(at, typ, unit=None):
    d = {"at": at, "type": typ}
    if unit is not None: d["unit"] = unit
    labels.append(d)
def D(at, w, kind): doors.append({"at": at, "width": w, "kind": kind})

# ---- core + public corridor ----
W([[19.21,1.4],[19.21,5.0]], 0.2)      # corridor east / core west
W([[19.11,4.56],[22.46,4.56]], 0.12)   # core N
W([[22.40,1.79],[22.40,4.62]], 0.12)   # core E
W([[19.11,1.85],[22.46,1.85]], 0.12)   # core S
W([[15.6,1.4],[15.6,5.0]], 0.15)       # corridor west
W([[9.2,1.5],[19.31,1.5]], 0.2)        # unit1 north / corridor south
W([[9.2,4.72],[19.31,4.72]], 0.2)        # unit0 south / corridor north
L([17.3,3.2], "corridor")
D([19.21,3.2], 1.0, "room")  # landing -> staircase

# ---- unit 0 (upper, 3.5) ----
W([[12.6,4.62],[12.6,9.7]], 0.12)       # bedA | living
W([[9.2,9.6],[21.6,9.6]], 0.12)        # south | north band
W([[17.2,4.72],[17.2,9.6]], 0.0)        # living | kitchen (open)
W([[19.3,4.62],[19.3,9.7]], 0.15)       # kitchen | loggia
W([[14.5,9.5],[14.5,13.8]], 0.12)      # bedB | hall
W([[16.6,9.5],[16.6,13.8]], 0.12)      # hall | bath/store
W([[16.5,11.2],[18.7,11.2]], 0.12)     # bath | store
W([[18.6,9.5],[18.6,13.8]], 0.12)      # bath/store | dining
L([11.0,7.3], "bedroom", 0)
L([15.0,7.3], "living", 0)
L([18.2,7.3], "kitchen", 0)
L([20.4,7.3], "balcony", 0)
L([12.5,11.5], "bedroom", 0)
L([15.5,11.5], "corridor", 0)
L([17.6,12.3], "bathroom", 0)
L([17.6,10.4], "storeroom", 0)
L([20.0,11.5], "dining", 0)
D([16.5,4.72], 1.0, "entrance")
D([12.6,7.3], 0.8, "room")
D([19.3,7.3], 0.8, "room")
D([14.5,10.2], 0.8, "room")
D([15.5,9.6], 0.9, "room")
D([16.6,12.3], 0.7, "room")
D([16.6,10.4], 0.7, "room")
D([18.95,9.6], 0.8, "room")

# ---- unit 1 (lower, 4.5) ----
W([[12.9,1.4],[12.9,5.0]], 0.12)       # bedE | hall
W([[12.8,3.0],[15.7,3.0]], 0.12)       # hall | bath1
W([[13.0,-3.0],[13.0,1.5]], 0.0)       # kitchen | living (open)
W([[10.9,-2.92],[21.6,-2.92]], 0.12)   # middle | lower wing
W([[15.7,-8.6],[15.7,-2.8]], 0.15)     # bedC | bedD + loggia east
W([[18.2,-8.6],[18.2,-2.8]], 0.12)     # bedD | bath2/store2
W([[18.1,-5.6],[21.6,-5.6]], 0.12)     # bath2 | store2
W([[10.9,-5.4],[15.8,-5.4]], 0.15)     # loggia north
L([11.0,3.3], "bedroom", 1)            # bedE
L([14.2,3.9], "corridor", 1)           # hall
L([14.2,2.3], "bathroom", 1)           # bath1
L([11.0,-1.0], "kitchen", 1)
L([17.5,-1.0], "living", 1)
L([12.9,-4.2], "bedroom", 1)           # bedC
L([16.8,-5.0], "bedroom", 1)           # bedD
L([19.8,-4.2], "bathroom", 1)          # bath2
L([19.8,-7.0], "storeroom", 1)         # store2
L([13.0,-6.9], "balcony", 1)           # loggia
D([15.6,3.9], 1.0, "entrance")
D([12.9,3.9], 0.8, "room")
D([14.2,3.0], 0.7, "room")
D([14.2,1.5], 0.9, "room")             # hall -> living
D([12.9,-2.92], 0.8, "room")           # -> bedC
D([16.5,-2.92], 0.8, "room")           # -> bedD
D([19.8,-2.92], 0.7, "room")           # -> bath2
D([19.8,-5.6], 0.7, "room")            # bath2 -> store2
D([13.0,-5.4], 0.8, "room")            # bedC -> loggia

out = {"facade": F,
       "walls": [{"path":[to_world(p) for p in w["path"]], "thickness": w["thickness"]} for w in walls],
       "labels": [dict(l, at=to_world(l["at"])) for l in labels],
       "doors": [dict(d, at=to_world(d["at"])) for d in doors]}
json.dump(out, open('/home/agent/work/dev/design.json','w'), indent=1)
json.dump(out, open('/home/agent/work/layout.json','w'), indent=1)
print("wrote design.json")
