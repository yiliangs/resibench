import json
from rot import ir

walls, labels, doors = [], [], []
def w(path, t):
    walls.append({"path": [list(ir(p)) for p in path], "thickness": t})
def H(v, u0, u1, t=0.12): w([(u0, v), (u1, v)], t)
def V(u, v0, v1, t=0.12): w([(u, v0), (u, v1)], t)
def Z(path): w(path, 0)
def lab(u, v, typ, unit=None):
    d = {"at": list(ir((u, v))), "type": typ}
    if unit is not None: d["unit"] = unit
    labels.append(d)
def door(u, v, wd=0.8, kind="room"):
    doors.append({"at": list(ir((u, v))), "width": wd, "kind": kind})

exec(open('plan.py').read())

json.dump({"facade": FACADE, "walls": walls, "labels": labels, "doors": doors}, open('layout.json', 'w'))
