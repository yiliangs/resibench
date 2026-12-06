"""Parametric layout in working frame (rotated -36 deg). Generates world-frame JSON."""
import json
from geom import to_world
from shapely.geometry import Point

FACADE = 0.25
T_DEM = 0.15
T_INT = 0.10
T_CORE = 0.12
T_LOG = 0.12

walls, labels, doors = [], [], []
def W(path, t): walls.append((path, t))
def L(x, y, ty, u=None): labels.append((x, y, ty, u))
def D(x, y, w, k): doors.append((x, y, w, k))

# ---------------- Unit 0 (west, 3.5 rooms, 95) ----------------
W([(15.0, -6.6), (15.0, 7.77)], T_DEM)
W([(8.5, 7.71), (15.0, 7.71)], 0.12)
W([(14.67, 7.71), (14.67, 10.7)], T_CORE)
W([(12.0, 4.0), (12.0, 7.71)], T_INT)
W([(8.5, 4.0), (12.0, 4.0)], T_INT)
W([(12.0, 4.0), (15.0, 4.0)], 0.0)
W([(8.5, -3.0), (15.0, -3.0)], T_INT)
W([(11.34, -6.6), (11.34, -3.0)], T_INT)
L(11.5, 9.3, 'bedroom', 0); L(10.2, 6.0, 'bedroom', 0)
L(13.4, 6.0, 'corridor', 0); L(11.5, 0.5, 'living', 0)
L(13.2, -4.5, 'kitchen', 0); L(9.9, -4.5, 'bathroom', 0)
D(15.0, 6.9, 0.95, 'entrance')
D(13.3, 7.71, 0.85, 'room'); D(12.0, 5.5, 0.85, 'room')
D(13.2, -3.0, 0.85, 'room'); D(10.0, -3.0, 0.85, 'room')

# ---------------- Unit 3 (south-center, 2.5 rooms, 63) ----------------
W([(21.0, -6.2), (21.0, 6.3)], T_DEM)
W([(15.0, 6.3), (21.0, 6.3)], T_DEM)
W([(17.95, -6.2), (17.95, 1.56)], T_INT)
W([(15.0, 1.56), (21.0, 1.56)], T_INT)
W([(15.0, 3.16), (21.0, 3.16)], T_INT)
W([(18.46, 3.16), (18.46, 6.3)], T_INT)
L(16.7, -2.0, 'living', 3); L(19.7, -2.0, 'bedroom', 3)
L(18.0, 2.35, 'corridor', 3); L(16.7, 4.7, 'kitchen', 3); L(19.7, 4.7, 'bathroom', 3)
D(21.0, 2.3, 0.95, 'entrance')
D(16.7, 1.56, 0.85, 'room'); D(19.7, 1.56, 0.85, 'room')
D(16.7, 3.16, 0.85, 'room'); D(19.7, 3.16, 0.85, 'room')

# ---------------- public corridor ----------------
W([(22.4, 6.3), (22.4, 7.77)], T_DEM)      # corridor east end / u1 hall
W([(21.58, 7.77), (22.4, 7.77)], T_DEM)    # u1 hall south-west / corridor
W([(22.4, -6.2), (22.4, 6.3)], T_DEM)      # leg east / u2 west
W([(15.7, 7.77), (16.1, 7.77)], T_CORE)  # seal shaft C / stair gap
W([(18.05, 7.77), (19.7, 7.77)], T_CORE)  # seal stair / elevator gap
L(18.0, 7.0, 'corridor')

# ---------------- Unit 1 (NE + east strip, 1.5 rooms studio, 36) ----------------
W([(21.58, 7.77), (21.58, 10.7)], T_CORE)  # against elevator / shaft B
W([(23.5, 6.3), (23.5, 8.94)], T_INT)    # hall east / living west
W([(21.58, 8.94), (29.0, 8.94)], T_INT)    # hall+living north / kitchen+bath south
W([(24.85, 8.94), (24.85, 10.7)], T_INT)   # kitchen east / bath west
W([(22.4, 6.3), (23.5, 6.3)], T_INT)       # hall south / living strip north
W([(25.4, 6.3), (29.0, 6.3)], T_INT)       # living arm south / loggia north
W([(25.4, 2.0), (25.4, 6.3)], T_LOG)       # living strip east / loggia west
W([(22.4, 2.0), (29.0, 2.0)], T_DEM)       # u1 south / u2 north
L(23.2, 7.6, 'corridor', 1); L(26.3, 7.6, 'living', 1)
L(23.2, 9.8, 'kitchen', 1); L(26.9, 9.8, 'bathroom', 1)
L(26.9, 4.2, 'balcony', 1)
D(22.4, 7.0, 0.95, 'entrance')
D(23.5, 7.6, 0.85, 'room')   # living arm
D(22.7, 8.94, 0.85, 'room')   # kitchen
D(26.5, 8.94, 0.85, 'room')   # bath (from living)
D(23.0, 6.3, 0.85, 'room')    # living strip from hall
D(26.5, 6.3, 0.85, 'room')    # living -> loggia

# ---------------- Unit 2 (SE, 1.5 rooms studio, 37) ----------------
W([(22.4, -0.6), (29.0, -0.6)], T_INT)     # living north / hall south
W([(27.4, -5.2), (27.4, -0.6)], T_INT)     # living east (clips facade jog)
W([(22.4, 0.4), (27.0, 0.4)], T_INT)       # hall north / kitchen+bath south
W([(24.95, 0.4), (24.95, 2.0)], T_INT)     # kitchen east / bath west
W([(26.97, 0.4), (26.97, 2.0)], T_INT)     # bath east / hall strip west
L(25.0, -3.0, 'living', 2)
L(24.0, -0.1, 'corridor', 2); L(23.7, 1.2, 'kitchen', 2)
L(26.0, 1.2, 'bathroom', 2)
D(22.4, 0.0, 0.95, 'entrance')
D(25.8, -0.6, 0.85, 'room')   # living
D(24.2, 0.4, 0.85, 'room')    # kitchen
D(26.97, 1.2, 0.85, 'room')   # bath

def build():
    out = {'facade': FACADE, 'walls': [], 'labels': [], 'doors': []}
    for path, t in walls:
        wp = [[round(v, 2) for v in to_world(Point(p)).coords[0]] for p in path]
        out['walls'].append({'path': wp, 'thickness': t})
    for x, y, ty, u in labels:
        wx, wy = to_world(Point(x, y)).coords[0]
        d = {'at': [round(wx, 2), round(wy, 2)], 'type': ty}
        if u is not None: d['unit'] = u
        out['labels'].append(d)
    for x, y, w, k in doors:
        wx, wy = to_world(Point(x, y)).coords[0]
        out['doors'].append({'at': [round(wx, 2), round(wy, 2)], 'width': w, 'kind': k})
    return out

if __name__ == '__main__':
    json.dump(build(), open('/home/agent/work/layout.json', 'w'), indent=1)
    print('wrote layout.json')
