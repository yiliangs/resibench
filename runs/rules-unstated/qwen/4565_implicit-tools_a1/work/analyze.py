import json, math
from shapely.geometry import Polygon, MultiPolygon
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/prompt.md')) if False else None
inp = {"floor_id": 4565, "units": 6, "outline": [[3.63, 8.4], [3.57, 8.42], [3.57, 8.43], [2.14, 8.81], [0.15, 9.33], [0.13, 9.22], [0.0, 9.26], [0.42, 10.87], [0.31, 10.9], [1.72, 16.29], [1.9, 16.24], [2.01, 16.66], [2.36, 18.01], [2.18, 18.06], [2.32, 18.6], [3.44, 22.86], [3.67, 22.8], [3.68, 22.82], [4.75, 22.54], [9.85, 21.2], [11.42, 20.79], [20.51, 18.41], [20.63, 18.38], [20.82, 18.33], [21.72, 18.09], [21.95, 18.03], [22.82, 17.8], [31.01, 15.65], [34.96, 14.62], [38.74, 13.63], [38.74, 13.61], [38.97, 13.55], [37.91, 9.47], [37.71, 8.74], [37.54, 8.79], [37.07, 7.01], [37.25, 6.96], [36.79, 5.21], [35.84, 1.57], [35.71, 1.6], [35.29, 0.0], [35.16, 0.03], [35.19, 0.14], [34.23, 0.4], [31.8, 1.03], [31.79, 0.99], [31.72, 1.01], [31.73, 1.05], [21.3, 3.78], [21.3, 3.77], [21.23, 3.78], [21.24, 3.8], [18.08, 4.63], [17.72, 4.72], [17.72, 4.71], [17.65, 4.73], [17.66, 4.74], [16.27, 5.1], [14.15, 5.66], [14.14, 5.65], [14.11, 5.65], [14.08, 5.66], [14.08, 5.68], [3.64, 8.42]], "plate_area": 511.16, "cores": [{"type": "staircase", "polygon": [[16.42, 14.78], [15.54, 11.41], [14.13, 11.78], [14.48, 13.11], [14.28, 13.17], [9.04, 14.54], [9.57, 16.57], [13.05, 15.66]]}, {"type": "staircase", "polygon": [[24.59, 10.45], [24.25, 9.12], [22.84, 9.49], [23.72, 12.86], [30.56, 11.06], [30.03, 9.03], [24.73, 10.42], [24.73, 10.41]]}], "programme": [{"unit_index": 0, "rooms": 3.5, "net_area": 63}, {"unit_index": 1, "rooms": 3.5, "net_area": 63}, {"unit_index": 2, "rooms": 3.5, "net_area": 70}, {"unit_index": 3, "rooms": 2.5, "net_area": 52}, {"unit_index": 4, "rooms": 3.5, "net_area": 70}, {"unit_index": 5, "rooms": 2.5, "net_area": 53}]}

th = math.atan(0.264)
c, s = math.cos(th), math.sin(th)
# local: s' along band, t' across
def to_local(p):
    x, y = p
    return (c*x - s*y + 2.4, s*x + c*y - 9.0)
def to_xy(q):
    a, b = q
    a -= 2.4; b += 9.0
    return (c*a + s*b, -s*a + c*b)

out = Polygon(inp['outline'])
print('outline area', out.area)
print('outline local bbox:')
loc = [to_local(p) for p in inp['outline']]
xs = [p[0] for p in loc]; ys = [p[1] for p in loc]
print(min(xs), max(xs), min(ys), max(ys))
for core in inp['cores']:
    poly = Polygon(core['polygon'])
    print(core['type'], 'area', poly.area)
    print('  local:', [(round(a,2), round(b,2)) for a,b in (to_local(p) for p in core['polygon'])])
# corner checks
for p in [[0.0,9.26],[3.44,22.86],[35.29,0.0],[38.97,13.55]]:
    print(p, '->', tuple(round(v,3) for v in to_local(p)))
