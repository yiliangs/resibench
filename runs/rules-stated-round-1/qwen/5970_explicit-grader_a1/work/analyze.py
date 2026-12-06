import json, math
from shapely.geometry import Polygon, box
from shapely import affinity

inp = json.load(open('input.json'))
outline = inp['outline']
cores = inp['cores']

# dominant long-edge direction: dx/dy ~ -0.1408
k = 0.14085
n = math.sqrt(1+k*k)
# t = across (v), s = along (u)
def to_ts(p):
    x,y = p
    return ((x + k*y)/n, (-k*x + y)/n)
def to_xy(p):
    t,s = p
    return ((t - k*s)/n, (k*t + s)/n)

O = [to_ts(p) for p in outline]
print("outline ts:")
for p in O: print(f"  ({p[0]:.3f}, {p[1]:.3f})")
print("cores ts:")
for c in cores:
    pts = [to_ts(p) for p in c['polygon']]
    ts = [p[0] for p in pts]; ss=[p[1] for p in pts]
    print(c['type'], f"t {min(ts):.3f}..{max(ts):.3f}  s {min(ss):.3f}..{max(ss):.3f}")
    for p in pts: print(f"   ({p[0]:.3f}, {p[1]:.3f})")
poly = Polygon(O)
print("area", poly.area, "valid", poly.is_valid)
