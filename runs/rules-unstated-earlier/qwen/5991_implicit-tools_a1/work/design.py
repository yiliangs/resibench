import json
import numpy as np
from geom import rotate_frame

TH = 39.049407189133916
to_local, to_world = rotate_frame(TH)

WALLS = []
LABELS = []
DOORS = []


def wall(pts, t):
    WALLS.append(([(float(a), float(b)) for a, b in pts], float(t)))


def label(x, y, typ, unit=None):
    LABELS.append(((float(x), float(y)), typ, unit))


def door(x, y, w, kind, d):
    DOORS.append(((float(x), float(y)), float(w), kind, (float(d[0]), float(d[1]))))


# ---------------- public corridor spine + lobbies ----------------
wall([(8.0, -0.8), (48.6, -0.8)], 0.2)
wall([(8.0, 1.2), (16.8, 1.2)], 0.2)
wall([(21.42, 1.2), (33.9, 1.2)], 0.2)
wall([(39.0, 1.2), (48.6, 1.2)], 0.2)
wall([(16.8, 1.2), (16.8, 4.12)], 0.2)
wall([(21.42, 1.2), (21.42, 4.12)], 0.2)
wall([(33.9, 1.2), (33.9, 3.7)], 0.2)
wall([(39.0, 1.2), (39.0, 3.7)], 0.2)
wall([(33.9, 3.7), (39.0, 3.7)], 0.2)
label(30.0, 0.2, 'corridor')

# ---------------- demising ----------------
wall([(25.9, -7.2), (25.9, -0.8)], 0.2)                      # U0 | U1
wall([(16.8, 1.2), (16.8, 4.12), (17.02, 4.12), (17.02, 9.17)], 0.2)   # U3 | lobbyA / stairA
wall([(17.02, 5.68), (18.57, 5.68), (18.57, 9.17), (21.42, 9.17), (21.42, 11.2)], 0.2)  # stairA wrap / U3|U2
wall([(26.8, 1.2), (26.8, 11.2)], 0.2)                      # unused block | U2
wall([(34.55, 3.18), (34.03, 8.19), (36.92, 8.5)], 0.2)     # U2 | stairB left+top
wall([(36.92, 8.5), (37.26, 5.25), (37.56, 4.95), (38.77, 5.12), (38.94, 3.59)], 0.2)                    # U2 | stairB right

# ================= UNIT 0 (3.5, 92) =================
wall([(13.6, -2.3), (23.6, -2.3)], 0.12)
wall([(13.6, -6.9), (13.6, -0.8)], 0.12)
wall([(16.8, -6.9), (16.8, -2.3)], 0.12)
wall([(20.4, -6.9), (20.4, -2.3)], 0.12)
wall([(23.6, -6.9), (23.6, -2.3)], 0.12)
wall([(23.6, -3.6), (25.9, -3.6)], 0.12)
label(11.0, -3.8, 'living', 0)
label(15.2, -4.5, 'kitchen', 0)
label(18.6, -4.5, 'bedroom', 0)
label(22.0, -4.5, 'bedroom', 0)
label(24.5, -5.2, 'bathroom', 0)
label(19.5, -1.6, 'corridor', 0)
door(19.5, -0.8, 1.0, 'entrance', (1, 0))
door(13.6, -1.6, 0.85, 'room', (0, 1))
door(15.2, -2.3, 0.85, 'room', (1, 0))
door(18.6, -2.3, 0.85, 'room', (1, 0))
door(22.0, -2.3, 0.85, 'room', (1, 0))
door(24.6, -3.6, 0.8, 'room', (1, 0))

# ================= UNIT 1 (4.5, 117) =================
wall([(28.6, -6.61), (38.6, -6.61)], 0.2)
label(33.0, -7.4, 'balcony', 1)
door(33.0, -6.61, 0.9, 'room', (1, 0))
wall([(31.8, -2.4), (45.8, -2.4)], 0.12)
wall([(31.8, -7.2), (31.8, -0.8)], 0.12)
wall([(35.0, -6.6), (35.0, -2.4)], 0.12)
wall([(38.6, -7.4), (38.6, -2.4)], 0.12)
wall([(42.2, -7.4), (42.2, -2.4)], 0.12)
wall([(45.8, -6.6), (45.8, -2.4)], 0.12)
wall([(45.8, -3.7), (48.2, -3.7)], 0.12)
label(28.7, -3.8, 'living', 1)
label(33.4, -4.6, 'kitchen', 1)
label(36.8, -4.6, 'bedroom', 1)
label(40.4, -4.8, 'bedroom', 1)
label(44.0, -4.6, 'bedroom', 1)
label(47.0, -5.0, 'bathroom', 1)
label(39.5, -1.6, 'corridor', 1)
door(36.0, -0.8, 1.0, 'entrance', (1, 0))
door(31.8, -1.6, 0.85, 'room', (0, 1))
door(33.4, -2.4, 0.85, 'room', (1, 0))
door(36.8, -2.4, 0.85, 'room', (1, 0))
door(40.4, -2.4, 0.85, 'room', (1, 0))
door(44.0, -2.4, 0.85, 'room', (1, 0))
door(47.0, -3.7, 0.8, 'room', (1, 0))

# ================= UNIT 3 (3.5, 92) =================
wall([(17.02, 9.17), (21.42, 9.17)], 0.12)
wall([(17.02, 9.17), (17.02, 13.4)], 0.12)
label(19.2, 10.0, 'storeroom', 3)
label(17.8, 7.4, 'storeroom', 3)
door(17.02, 8.2, 0.8, 'room', (0, 1))
door(17.02, 10.2, 0.8, 'room', (0, 1))
wall([(8.4, 4.2), (11.85, 4.2)], 0.12)
wall([(11.85, 1.2), (11.85, 13.4)], 0.12)
wall([(11.85, 4.2), (17.02, 4.2)], 0.12)
wall([(14.6, 4.2), (14.6, 13.4)], 0.12)
wall([(14.6, 7.6), (17.02, 7.6)], 0.12)
label(10.2, 5.9, 'bedroom', 3)
label(10.2, 2.7, 'bedroom', 3)
label(13.3, 8.5, 'living', 3)
label(15.8, 5.9, 'bathroom', 3)
label(15.8, 10.5, 'kitchen', 3)
label(14.5, 2.7, 'corridor', 3)
door(14.5, 1.2, 1.0, 'entrance', (1, 0))
door(11.85, 2.7, 0.85, 'room', (0, 1))
door(11.85, 5.9, 0.85, 'room', (0, 1))
door(13.3, 4.2, 0.85, 'room', (1, 0))
door(15.8, 4.2, 0.85, 'room', (1, 0))
door(14.6, 10.5, 0.85, 'room', (0, 1))

# ================= UNIT 2 (4.5, 117) =================
wall([(37.2, 10.6), (44.6, 10.6)], 0.2)
label(40.6, 11.8, 'balcony', 2)
door(40.6, 10.6, 0.9, 'room', (1, 0))
wall([(44.6, 1.2), (44.6, 10.6)], 0.2)
wall([(44.6, 7.7), (48.2, 7.7)], 0.2)
label(46.0, 4.5, 'balcony', 2)
door(44.6, 4.5, 0.9, 'room', (0, 1))
wall([(26.8, 3.0), (33.9, 3.0)], 0.12)
wall([(29.6, 3.0), (29.6, 11.0)], 0.12)
wall([(29.6, 5.0), (34.3, 5.0)], 0.0)
wall([(39.8, 6.0), (39.8, 10.6)], 0.12)
wall([(42.1, 6.0), (42.1, 10.6)], 0.12)
wall([(39.8, 6.0), (44.6, 6.0)], 0.12)
wall([(39.0, 3.7), (44.6, 3.7)], 0.12)
wall([(41.6, 1.2), (41.6, 3.7)], 0.12)
wall([(36.92, 8.5), (39.8, 8.5)], 0.12)
label(28.2, 7.0, 'bedroom', 2)
label(31.0, 7.5, 'living', 2)
label(31.5, 4.0, 'kitchen', 2)
label(40.8, 8.3, 'bedroom', 2)
label(43.3, 8.3, 'bedroom', 2)
label(40.5, 4.8, 'corridor', 2)
label(40.3, 2.4, 'bathroom', 2)
label(42.8, 2.4, 'storeroom', 2)
label(30.0, 2.1, 'corridor', 2)
door(30.0, 1.2, 1.0, 'entrance', (1, 0))
door(28.2, 3.0, 0.85, 'room', (1, 0))
door(31.5, 3.0, 0.85, 'room', (1, 0))
door(39.35, 8.5, 0.85, 'room', (1, 0))
door(40.8, 6.0, 0.85, 'room', (1, 0))
door(43.3, 6.0, 0.85, 'room', (1, 0))
door(40.3, 3.7, 0.8, 'room', (1, 0))
door(42.8, 3.7, 0.8, 'room', (1, 0))


def _extend(pts, e=0.07):
    p = [np.array(q, dtype=float) for q in pts]
    if len(p) < 2 or np.allclose(p[0], p[-1]):
        return pts
    d0 = p[0] - p[1]
    d0 /= np.linalg.norm(d0)
    d1 = p[-1] - p[-2]
    d1 /= np.linalg.norm(d1)
    p[0] = p[0] + d0 * e
    p[-1] = p[-1] + d1 * e
    return [tuple(q) for q in p]


def build():
    walls = []
    for pts, t in WALLS:
        w = to_world(_extend(pts) if t > 0 else pts)
        walls.append({'path': [[round(float(x), 2), round(float(y), 2)] for x, y in w], 'thickness': t})
    labels = []
    for (x, y), typ, unit in LABELS:
        wx, wy = to_world([(x, y)])[0]
        d = {'at': [round(float(wx), 2), round(float(wy), 2)], 'type': typ}
        if unit is not None:
            d['unit'] = unit
        labels.append(d)
    doors = []
    for (x, y), w, kind, d in DOORS:
        wx, wy = to_world([(x, y)])[0]
        doors.append({'at': [round(float(wx), 2), round(float(wy), 2)], 'width': w, 'kind': kind})
    return {'facade': 0.3, 'walls': walls, 'labels': labels, 'doors': doors}


if __name__ == '__main__':
    out = build()
    json.dump(out, open('/home/agent/work/layout.json', 'w'))
    print('walls', len(out['walls']), 'labels', len(out['labels']), 'doors', len(out['doors']))
