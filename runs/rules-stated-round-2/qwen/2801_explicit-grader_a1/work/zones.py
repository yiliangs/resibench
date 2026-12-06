from data import *
from shapely.geometry import box
from shapely.ops import unary_union

core_union = unary_union([p for t,p in cores])
facade = 0.3
interior = loc_outline.buffer(-facade, join_style=2)
print("interior area (no facade):", round(interior.area,2))
print("core area:", round(core_union.area,2))
print("outline perimeter:", round(loc_outline.length,2))

def zone_area(v0, v1):
    z = box(-2, v0, 16, v1).intersection(loc_outline)
    gross = z.area
    net_int = z.intersection(interior).difference(core_union).area
    return gross, net_int

for (v0,v1) in [(2.0,12.08),(12.08,24.0),(24.0,33.93),(33.93,46.5),
                (2.0,12.08),(12.08,23.0),(23.0,33.93),(33.93,46.5),
                (2.0,13.0),(13.0,24.0),(24.0,35.0),(35.0,46.5)]:
    g,n = zone_area(v0,v1)
    print(f"V {v0}-{v1}: gross {g:.1f}  interior-minus-core {n:.1f}")
