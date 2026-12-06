import json, math
import numpy as np
from shapely.geometry import Polygon
from render import Canvas

data = json.load(open('input.json'))
outline = Polygon(data['outline'])
cores = [Polygon(c['polygon']) for c in data['cores']]

ang = math.radians(-29.5)
e1 = np.array([math.cos(ang), math.sin(ang)])   # along bar, pointing SE
e2 = np.array([-math.sin(ang), math.cos(ang)])  # perpendicular, pointing NE side
def rot(p):
    return (float(np.dot(p, e1)), float(np.dot(p, e2)))

pts = [rot(p) for p in data['outline']]
us = [p[0] for p in pts]; vs = [p[1] for p in pts]
print('u range', min(us), max(us), 'v range', min(vs), max(vs))
for i,c in enumerate(cores):
    cp = [rot(p) for p in c.exterior.coords]
    print('core', i, 'u', round(min(p[0] for p in cp),2), round(max(p[0] for p in cp),2),
          'v', round(min(p[1] for p in cp),2), round(max(p[1] for p in cp),2))

# render in rotated frame
S = 20
umin, umax = min(us)-1, max(us)+1
vmin, vmax = min(vs)-1, max(vs)+1
W = int((umax-umin)*S); H = int((vmax-vmin)*S)
cv = Canvas(W, H)
def tx(p): return ((p[0]-umin)*S, H-(p[1]-vmin)*S)
cv.fill_poly([tx(p) for p in pts], (245,245,220))
for gx in range(int(umin), int(umax)+1):
    cv.line(tx((gx,vmin)), tx((gx,vmax)), (220,220,220), 1)
    cv.text(int(tx((gx,vmin))[0])+2, H-12, str(gx), (150,0,0))
for gy in range(int(vmin), int(vmax)+1):
    cv.line(tx((umin,gy)), tx((umax,gy)), (220,220,220), 1)
    cv.text(2, int(tx((umin,gy))[1])-6, str(gy), (150,0,0))
for c in cores:
    cp = [rot(p) for p in c.exterior.coords]
    cv.fill_poly([tx(p) for p in cp], (130,130,130))
# outline
for a,b in zip(pts, pts[1:]+pts[:1]):
    cv.line(tx(a), tx(b), (0,0,0), 2)
cv.save('rot.png')
print('saved rot.png', W, H)
