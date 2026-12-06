import json
from geom import OUT_ST, CORES_ST, st_to_xy, DATA
from check import assign

FACADE = 0.3
B = 5.46          # unit1/unit0 boundary in the top band (S coord)
walls = []
labels = []
doors = []

def W(path, t): walls.append((path, t))
def L(p, typ, u=None): labels.append((p, typ, u))
def D(p, w, kind): doors.append((p, w, kind))

# ---- unit boundary / core demising ----
W([[5.18,0],[5.18,7.28],[B,7.28],[B,10.83]], 0.15)   # unit1 right boundary (jog at core top)
W([[8.44,0],[8.44,7.28]], 0.15)                      # unit0 left boundary up to core top
W([[5.18,7.28],[8.44,7.28]], 0.15)                   # core top demising
W([[8.44,7.28],[8.44,10.83]], 0.13)                  # living / bedroom2 (top-middle)
# shaft demising ring (in public corridor)
W([[7.72,0.46],[8.44,0.46],[8.44,0.93],[7.72,0.93],[7.72,0.46]], 0.10)

# ---- public corridor: bottom-middle S5.18..8.44, T0..3.47 ----
L([6.4,1.6], "corridor")

# ================= UNIT 1 (left, 2.5 rooms, target 57) =================
W([[-1.44,5.0],[5.18,5.0]], 0.12)
W([[3.6,0],[3.6,5.0]], 0.12)
W([[-1.44,2.6],[3.6,2.6]], 0.12)
W([[1.8,2.6],[1.8,5.0]], 0.12)
W([[2.0,5.0],[2.0,10.83]], 0.12)
L([0.5,8.0], "bedroom", 1)
L([3.7,8.0], "living", 1)
L([1.5,1.3], "kitchen", 1)
L([2.7,3.8], "bathroom", 1)
L([0.9,3.8], "storeroom", 1)
L([4.4,2.5], "corridor", 1)
D([5.18,2.0], 0.95, "entrance")
D([3.6,1.3], 0.8, "room")
D([3.6,3.8], 0.8, "room")
D([0.9,2.6], 0.7, "room")
D([4.4,5.0], 0.8, "room")
D([2.0,6.5], 0.8, "room")

# ================= UNIT 0 (right, 3.5 rooms, target 70) =================
W([[8.44,4.5],[15.02,4.5]], 0.13)     # top/bottom split (right part)
W([[10.0,0],[10.0,3.3]], 0.13)        # hall-main right wall (opens to passage above T3.3)
W([[10.0,3.3],[15.02,3.3]], 0.13)     # passage top / rooms below
W([[12.5,0],[12.5,3.3]], 0.13)        # kitchen/bath divider
W([[14.0,0],[14.0,3.3]], 0.13)        # bath/store divider
W([[11.0,4.5],[11.0,7.6]], 0.13)      # living/bedroom1 divider
W([[11.0,7.6],[15.02,7.6]], 0.13)     # bedroom1/living-upper divider
W([[15.02,5.99],[15.02,10.83]], 0.15) # loggia (balcony) wall at right bump
L([10.0,6.0], "living", 0)            # living (L-shaped, wraps right-upper)
L([13.5,6.0], "bedroom", 0)           # bedroom1 (right lower top)
L([7.0,9.2], "bedroom", 0)            # bedroom2 (top-middle)
L([15.6,8.0], "balcony", 0)           # recessed loggia in right bump
L([11.2,1.5], "kitchen", 0)
L([13.2,1.5], "bathroom", 0)
L([14.5,1.5], "storeroom", 0)
L([9.2,2.2], "corridor", 0)           # L-shaped hall + passage
D([8.44,2.0], 0.95, "entrance")
D([11.2,3.3], 0.8, "room")            # passage/kitchen
D([13.2,3.3], 0.8, "room")            # passage/bathroom
D([14.5,3.3], 0.7, "room")            # passage/storeroom
D([9.2,4.5], 0.9, "room")             # hall/living
D([11.0,6.0], 0.8, "room")            # living/bedroom1
D([8.44,9.2], 0.8, "room")            # living/bedroom2
D([15.02,8.5], 0.9, "room")           # living/balcony

def build():
    ws = [{"path": [list(p) for p in path], "thickness": t} for path, t in walls]
    ls = []
    for p, typ, u in labels:
        d = {"at": list(p), "type": typ}
        if u is not None: d["unit"] = u
        ls.append(d)
    ds = [{"at": list(p), "width": w, "kind": k} for p, w, k in doors]
    return ws, ls, ds

def to_xy_layout():
    ws, ls, ds = build()
    def cv(p):
        x, y = st_to_xy(p)
        return [round(x, 2), round(y, 2)]
    return {
        "facade": FACADE,
        "walls": [{"path": [cv(p) for p in w["path"]], "thickness": w["thickness"]} for w in ws],
        "labels": [{"at": cv(l["at"]), "type": l["type"], **({"unit": l["unit"]} if "unit" in l else {})} for l in ls],
        "doors": [{"at": cv(d["at"]), "width": d["width"], "kind": d["kind"]} for d in ds],
    }

if __name__ == "__main__":
    cores_st = [{"type": t, "polygon": pts} for t, pts in CORES_ST]
    ws, ls, ds = build()
    print("=== ST-frame check ===")
    units, parts, rows, used = assign(OUT_ST, FACADE, ws, cores_st, ls)
    print("targets: unit0=70, unit1=57")
    from validate import validate
    validate(OUT_ST, FACADE, ws, cores_st, ls, ds)
