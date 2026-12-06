import json
import shapely
from shapely.geometry import Polygon, LineString

data = json.load(open('/home/agent/work/input.json'))
OUT = Polygon(data['outline'])

def xrange_at(y):
    inter = OUT.boundary.intersection(LineString([(-2, y), (22, y)]))
    cs = shapely.get_coordinates(inter)
    return float(cs[:,0].min()), float(cs[:,0].max())

W, L, D = [], [], []
def hw(y, x0, x1, t):
    W.append({"path": [[round(x0,2), round(y,2)], [round(x1,2), round(y,2)]], "thickness": t})
def vw(x, y0, y1, t):
    W.append({"path": [[round(x,2), round(y0,2)], [round(x,2), round(y1,2)]], "thickness": t})
def lab(x, y, typ, unit=None):
    d = {"at": [round(x,2), round(y,2)], "type": typ}
    if unit is not None: d["unit"] = unit
    L.append(d)
def door(x, y, w, kind):
    D.append({"at": [round(x,2), round(y,2)], "width": w, "kind": kind})
def hspan(y, inset=0.0):
    a, b = xrange_at(y); return a+inset, b-inset
def E(y):
    return xrange_at(y)[1]
def Wst(y):
    return xrange_at(y)[0]

# zone party walls
a,b = hspan(17.5); hw(17.5, a, b, 0.2)
a,b = hspan(37.6); hw(37.6, a, b, 0.2)

# ================= SOUTH ZONE =================
# stair S x11.87-16 y7.51-10.03 ; landing x10.37-11.87
a,b = hspan(7.51); hw(7.51, a, b, 0.2)
a,_ = hspan(10.03); hw(10.03, a, 8.6, 0.12)
hw(10.03, 8.6, 10.37, 0.12)
_,b = hspan(10.03); hw(10.03, 10.37, b, 0.2)
vw(10.37, 7.51, 10.03, 0.15)
lab(11.1, 8.8, 'corridor')
door(11.1, 7.51, 1.0, 'entrance')
door(11.1, 10.03, 1.0, 'entrance')

# unit4 (y0-7.51) 3.5/77
vw(9.0, 0.0, 7.51, 0.12)
a,_ = hspan(3.85); hw(3.85, a, 9.0, 0.12)
hw(4.4, 9.0, E(4.4), 0.12)
vw(10.6, 4.4, 7.51, 0.12)
vw(12.2, 4.4, 7.51, 0.12)
hw(4.4, 12.2, E(4.4), 0.0)
lab(6.7, 2.0, 'bedroom', 4); lab(6.7, 5.6, 'bedroom', 4)
lab(12.5, 2.2, 'living', 4); lab(9.8, 6.0, 'bathroom', 4)
lab(11.4, 6.0, 'corridor', 4); lab(14.0, 6.0, 'kitchen', 4)
door(9.0, 2.0, 0.8, 'room'); door(9.0, 4.1, 0.8, 'room')
door(11.4, 4.4, 0.8, 'room'); door(10.6, 6.0, 0.7, 'room'); door(12.2, 6.0, 0.8, 'room')

# unit5 (north y10.03-17.5 + west band) 3.5/77
vw(8.6, 10.03, 17.5, 0.12)
hw(13.4, Wst(13.4), 8.6, 0.12)        # main bedroom / unused
hw(13.9, 8.6, E(13.9), 0.12)          # living / north strip
vw(10.2, 13.9, 17.5, 0.12)
vw(11.8, 13.9, 17.5, 0.12)
hw(13.9, 11.8, E(13.9), 0.0)
vw(13.5, 10.03, 12.0, 0.12)          # carve unused SE corner
hw(12.0, 13.5, E(12.0), 0.12)
lab(6.5, 8.8, 'bedroom', 5)           # west band bedroom
lab(6.5, 15.3, 'bedroom', 5)          # main bedroom
lab(11.5, 11.5, 'living', 5)
lab(9.4, 15.6, 'bathroom', 5); lab(11.0, 15.6, 'corridor', 5); lab(13.8, 15.6, 'kitchen', 5)
door(9.4, 10.03, 0.8, 'room')         # band bedroom <- living
door(8.6, 13.6, 0.8, 'room')          # main bedroom <- living
door(11.0, 13.9, 0.8, 'room'); door(10.2, 15.6, 0.7, 'room'); door(11.8, 15.6, 0.8, 'room')

# ================= MIDDLE ZONE =================
# stair M x9.5-13.62 y27.51-30.11 ; landing x8.0-9.5
a,b = hspan(27.51); hw(27.51, a, b, 0.2)
a,_ = hspan(30.11); hw(30.11, a, 8.0, 0.12)
_,b = hspan(30.11); hw(30.11, 8.0, b, 0.2)
vw(8.0, 27.51, 30.11, 0.15)
lab(8.75, 28.8, 'corridor')
door(8.2, 27.51, 1.0, 'entrance'); door(8.75, 30.11, 1.0, 'entrance')

# unit3 (south y17.5-27.51) 4.5/93
vw(7.2, 17.5, 27.51, 0.12)
hw(21.0, Wst(21.0), 7.2, 0.12)
hw(24.3, Wst(24.3), 7.2, 0.12)
hw(23.0, 7.2, 10.0, 0.12)
vw(8.5, 23.0, 27.51, 0.12)
vw(10.0, 23.0, 27.51, 0.12)
hw(23.0, 10.0, E(23.0), 0.0)
vw(12.5, 17.5, 22.0, 0.12)           # carve unused SE corner
hw(22.0, 12.5, E(22.0), 0.12)
lab(5.0, 19.2, 'bedroom', 3); lab(5.0, 22.6, 'bedroom', 3); lab(5.0, 25.9, 'bedroom', 3)
lab(11.5, 20.2, 'living', 3); lab(9.25, 25.2, 'bathroom', 3)
lab(7.75, 25.2, 'corridor', 3); lab(12.5, 25.2, 'kitchen', 3)
door(7.2, 19.2, 0.8, 'room'); door(7.2, 22.6, 0.8, 'room'); door(7.2, 25.9, 0.8, 'room')
door(7.75, 23.0, 0.8, 'room'); door(8.5, 25.2, 0.7, 'room')

# unit2 (north y30.11-37.6 + west band) 3.5/78
vw(7.0, 30.11, 37.6, 0.12)
hw(33.9, Wst(33.9), 7.0, 0.12)
hw(33.4, 7.0, E(33.4), 0.12)
vw(9.0, 33.4, 37.6, 0.12)
vw(10.6, 33.4, 37.6, 0.12)
hw(33.4, 10.6, E(33.4), 0.0)
lab(4.8, 28.8, 'bedroom', 2)          # west band
lab(4.8, 31.9, 'bedroom', 2)
lab(11.0, 31.7, 'living', 2); lab(8.0, 35.4, 'bathroom', 2)
lab(9.8, 35.4, 'corridor', 2); lab(12.2, 35.4, 'kitchen', 2)
door(7.0, 31.9, 0.8, 'room'); door(7.5, 30.11, 0.8, 'room')
door(9.8, 33.4, 0.8, 'room'); door(9.0, 35.4, 0.7, 'room'); door(10.6, 35.4, 0.8, 'room')

# ================= NORTH ZONE =================
# stair N x7.64-11.76 y47.58-50.15 ; landing x6.14-7.64
a,b = hspan(47.58); hw(47.58, a, b, 0.2)
a,_ = hspan(50.15); hw(50.15, a, 6.14, 0.12)
_,b = hspan(50.15); hw(50.15, 6.14, b, 0.2)
vw(6.14, 47.58, 50.15, 0.15)
lab(6.9, 48.9, 'corridor')
door(6.9, 47.58, 1.0, 'entrance'); door(6.9, 50.15, 1.0, 'entrance')

# unit1 (south y37.6-47.58) 4.5/93
vw(6.5, 37.6, 47.58, 0.12)
hw(41.0, Wst(41.0), 6.5, 0.12)
hw(44.3, Wst(44.3), 6.5, 0.12)
hw(43.0, 6.5, 9.7, 0.12)
vw(8.0, 43.0, 47.58, 0.12)
vw(9.7, 43.0, 47.58, 0.12)
hw(43.0, 9.7, E(43.0), 0.0)
vw(10.0, 37.6, 41.2, 0.12)            # carve unused SE corner
hw(41.2, 10.0, E(41.2), 0.12)
lab(4.2, 39.2, 'bedroom', 1); lab(4.2, 42.6, 'bedroom', 1); lab(4.2, 45.9, 'bedroom', 1)
lab(8.5, 39.5, 'living', 1); lab(8.85, 45.2, 'bathroom', 1)
lab(7.2, 45.2, 'corridor', 1); lab(11.5, 45.2, 'kitchen', 1)
door(6.5, 39.2, 0.8, 'room'); door(6.5, 42.6, 0.8, 'room'); door(6.5, 45.9, 0.8, 'room')
door(7.2, 43.0, 0.8, 'room'); door(8.0, 45.2, 0.7, 'room')

# unit0 (north y50.15-57.7 + west band) 3.5/78
vw(6.14, 50.15, 57.7, 0.12)
hw(54.8, Wst(54.8), 6.14, 0.12)
hw(53.4, 6.14, E(53.4), 0.12)
vw(8.2, 53.4, 57.7, 0.12)
vw(9.8, 53.4, 57.7, 0.12)
hw(53.4, 9.8, E(53.4), 0.0)
lab(3.0, 48.9, 'bedroom', 0)          # west band
lab(3.0, 51.9, 'bedroom', 0)
lab(9.5, 51.7, 'living', 0); lab(7.2, 55.4, 'bathroom', 0)
lab(9.0, 55.4, 'corridor', 0); lab(11.0, 55.4, 'kitchen', 0)
door(6.14, 51.9, 0.8, 'room'); door(5.5, 50.15, 0.8, 'room')
door(9.0, 53.4, 0.8, 'room'); door(8.2, 55.4, 0.7, 'room'); door(9.8, 55.4, 0.8, 'room')

json.dump({"facade":0.3,"walls":W,"labels":L,"doors":D}, open('/home/agent/work/layout.json','w'))
print('walls',len(W),'labels',len(L),'doors',len(D))
