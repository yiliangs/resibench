import json, math
from shapely.geometry import Polygon

data = json.load(open('/home/agent/work/prompt.md')) if False else None
inp = {"floor_id": 4067, "units": 6, "outline": [[7.73, 16.61], [7.7, 16.67], [6.43, 19.15], [7.44, 19.82], [6.74, 21.19], [3.86, 26.84], [2.77, 26.41], [1.37, 29.13], [1.34, 29.19], [0.0, 31.78], [1.0, 32.45], [0.75, 32.95], [0.76, 32.95], [0.69, 33.09], [9.56, 37.59], [9.78, 37.71], [10.17, 37.9], [10.25, 37.75], [10.34, 37.58], [13.68, 30.97], [13.78, 30.78], [13.23, 30.5], [14.15, 28.71], [14.33, 28.8], [14.72, 29.0], [18.23, 22.07], [18.22, 22.06], [18.29, 21.92], [18.27, 21.91], [21.72, 15.35], [21.34, 15.15], [21.16, 15.05], [22.08, 13.27], [22.59, 13.54], [22.74, 13.24], [26.45, 6.06], [26.57, 5.84], [26.75, 5.48], [26.47, 5.34], [22.76, 3.43], [22.77, 3.42], [23.14, 2.35], [20.4, 0.93], [19.79, 1.89], [16.46, 0.17], [16.46, 0.16], [16.14, 0.0], [14.11, 3.94], [14.19, 3.98], [13.74, 4.85], [12.66, 6.94], [13.7, 7.64], [11.66, 11.61], [10.32, 14.23], [9.2, 13.78], [7.82, 16.45]],
"cores": [{"type": "staircase", "polygon": [[12.85, 30.5], [13.91, 28.45], [9.76, 26.31], [8.71, 28.36]]}, {"type": "staircase", "polygon": [[21.85, 12.98], [17.66, 10.82], [16.6, 12.87], [20.79, 15.04]]}, {"type": "shaft", "polygon": [[18.33, 9.82], [18.53, 9.43], [18.35, 9.33], [18.14, 9.73]]}]}

c, s = 2/math.sqrt(5), 1/math.sqrt(5)
def rot(p):
    x, y = p
    return (round(c*x + s*y, 3), round(-s*x + c*y, 3))
def unrot(p):
    u, v = p
    return (round(c*u - s*v, 2), round(s*u + c*v, 2))

poly = Polygon(inp['outline'])
print('area', poly.area)
pts = [rot(p) for p in inp['outline']]
us = [p[0] for p in pts]; vs = [p[1] for p in pts]
print('u range', min(us), max(us), 'v range', min(vs), max(vs))
for p, q in zip(pts, pts[1:]+pts[:1]):
    print(p, q)
print('cores:')
for core in inp['cores']:
    print(core['type'], [rot(p) for p in core['polygon']], Polygon(core['polygon']).area)
