from frame import OF, CF, DATA, OUTLINE, CORES, to_frame, from_frame
from shapely.geometry import Polygon
import math
fac=0.3
INT=OF.buffer(-fac)
print("INTERIOR bounds", tuple(round(v,2) for v in INT.bounds))
print("INTERIOR vertices:")
for x,y in INT.exterior.coords:
    print(f"  ({x:.2f},{y:.2f})")
for i,p in enumerate(CF):
    print(f"CORE {i} {DATA['cores'][i]['type']}:")
    for x,y in p.exterior.coords:
        print(f"  ({x:.2f},{y:.2f})")
