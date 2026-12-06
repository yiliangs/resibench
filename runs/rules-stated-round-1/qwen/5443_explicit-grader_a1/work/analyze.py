import json, math
from shapely.geometry import Polygon, LineString
from shapely import affinity

S13 = math.sqrt(13.0)
# u along (3,-2)/sqrt13 (band axis, down-right), v along (2,3)/sqrt13 (up-right)
def to_uv(p):
    x, y = p
    return ((3*x - 2*y)/S13, (2*x + 3*y)/S13)
def to_xy(p):
    u, v = p
    return ((3*u + 2*v)/S13, (-2*u + 3*v)/S13)

inp = json.load(open('input.json'))
out = inp['outline']
uv = [to_uv(p) for p in out]
print("OUTLINE in (u,v):")
for i, (p, q) in enumerate(zip(out, uv)):
    print(f"{i:2d} xy={p}  uv=({q[0]:7.3f},{q[1]:7.3f})")
print("\nCORES in (u,v):")
for c in inp['cores']:
    print(c['type'])
    for p in c['polygon']:
        q = to_uv(p)
        print(f"   xy={p} uv=({q[0]:7.3f},{q[1]:7.3f})")
poly = Polygon(out)
print("area", poly.area)
# edges parallel to axis: classify
print("\nAxis-parallel edges (constant u or v), length>0.5:")
n = len(uv)
for i in range(n):
    a, b = uv[i], uv[(i+1) % n]
    du, dv = b[0]-a[0], b[1]-a[1]
    L = math.hypot(du, dv)
    if L < 0.5: continue
    if abs(du) < 0.02:
        print(f"edge {i:2d}->{(i+1)%n:2d} const u={a[0]:7.3f} v {min(a[1],b[1]):7.3f}..{max(a[1],b[1]):7.3f} L={L:5.2f}")
    elif abs(dv) < 0.02:
        print(f"edge {i:2d}->{(i+1)%n:2d} const v={a[1]:7.3f} u {min(a[0],b[0]):7.3f}..{max(a[0],b[0]):7.3f} L={L:5.2f}")
    else:
        ang = math.degrees(math.atan2(dv, du))
        print(f"edge {i:2d}->{(i+1)%n:2d} OBLIQUE ang={ang:7.2f} L={L:5.2f}  a=({a[0]:7.3f},{a[1]:7.3f}) b=({b[0]:7.3f},{b[1]:7.3f})")
