import json
from geom import DATA
from design import to_xy_layout
from check import assign
from validate import validate

lay = to_xy_layout()
outline = DATA["outline"]
cores = DATA["cores"]
print("=== XY-frame area check ===")
units, parts, rows, used = assign(outline, lay["facade"], lay["walls"], cores, lay["labels"])
print("targets: unit0=70, unit1=57")
print("=== XY-frame door/connectivity check ===")
validate(outline, lay["facade"], lay["walls"], cores, lay["labels"], lay["doors"])

with open("layout.json", "w") as f:
    json.dump(lay, f, separators=(",", ":"))
print("wrote layout.json")
