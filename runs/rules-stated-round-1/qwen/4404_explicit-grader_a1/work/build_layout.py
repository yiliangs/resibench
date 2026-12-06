from build import *
import json

W = []   # (path_uv, thickness)
L = []   # (uv, type, unit)
D = []   # (uv, width, kind)

def wall(pts, t):
    W.append((pts, t))

def lab(u, v, t, unit=None):
    L.append(((u, v), t, unit))

def door(u, v, w, k):
    D.append(((u, v), w, k))

F = FACADE
# ---- core / demising walls ----
# stair S: u 4.81..12.17, v 8.95..11.68
wall([(0.25, 8.85), (12.27, 8.85)], 0.2)          # south face (also unit1/2 north)
wall([(4.71, 8.85), (4.71, 11.78)], 0.2)          # west face
wall([(12.27, 8.85), (12.27, 11.78)], 0.2)        # east face
wall([(4.71, 11.78), (10.625, 11.78)], 0.2)       # north face west part
wall([(12.075, 11.78), (12.27, 11.78)], 0.2)      # north face east part
# stair N: u 10.57..16.16, v 34.08..36.57
wall([(12.075, 33.98), (16.16, 33.98)], 0.2)      # south face (unit3 north)
wall([(12.075, 36.67), (16.16, 36.67)], 0.2)      # north face (unit4 south)
# corridor south u 10.7..12.0 v 11.88..34.08
wall([(10.7, 11.78), (10.7, 34.08)], 0.15)        # west wall
wall([(12.0, 11.78), (12.0, 34.08)], 0.15)        # east wall
# corridor north u 10.7..12.0 v 36.57..46.3
wall([(10.7, 36.57), (10.7, 46.3)], 0.15)
wall([(12.0, 36.57), (12.0, 46.3)], 0.15)
wall([(10.7, 46.3), (12.0, 46.3)], 0.15)          # north end cap
# demising unit0/unit6 (embeds shaft v19.88 u9.42..10.62)
wall([(1.9, 19.885), (10.625, 19.885)], 0.24)
# demising unit0/unit5
wall([(3.7, 35.3), (10.57, 35.3)], 0.2)
# demising unit1/unit2 south block
wall([(7.6, 0.25), (7.6, 8.85)], 0.2)
# demising unit1 weststrip / unit6
wall([(0.25, 12.08), (4.71, 12.08)], 0.2)
# demising unit2 regionB east / unit3
wall([(12.075, 19.97), (16.1, 19.97)], 0.2)
# unit2 east strip / regionB east internal (same unit) - none
# unit1 south / weststrip internal wall with door
wall([(0.25, 8.85), (7.6, 8.85)], 0.2)  # already stair south wall covers; keep

# ================= UNIT 0 (region C west south) 4.5 rooms =================
# footprint u facade..10.625, v 20.005..35.2
# hall strip u 7.3..8.4 ; service u 8.5..10.625 ; west rooms u facade..7.2
wall([(7.25, 20.005), (7.25, 35.2)], 0.1)         # west rooms / hall
wall([(8.45, 22.0), (8.45, 35.2)], 0.1)           # hall / service
wall([(8.45, 22.0), (10.625, 22.0)], 0.1)         # vestibule north
wall([(7.25, 23.85), (3.7, 23.85)], 0.1)          # living/bed1
wall([(7.25, 27.65), (3.7, 27.65)], 0.1)          # bed1/bed2
wall([(7.25, 31.45), (3.7, 31.45)], 0.1)          # bed2/bed3
wall([(8.45, 25.05), (10.625, 25.05)], 0.1)       # kitchen/bath1
wall([(8.45, 28.9), (10.625, 28.9)], 0.24)        # bath1/bath2 (shaft v28.9)
wall([(8.45, 30.95), (10.625, 30.95)], 0.24)      # bath2/storage (shaft v30.95)
lab(5.4, 21.9, 'living', 0)
lab(5.4, 25.7, 'bedroom', 0)
lab(5.4, 29.5, 'bedroom', 0)
lab(5.4, 33.3, 'bedroom', 0)
lab(7.85, 29.0, 'corridor', 0)
lab(9.5, 23.5, 'kitchen', 0)
lab(9.5, 27.0, 'bathroom', 0)
lab(9.5, 29.9, 'bathroom', 0)
lab(9.5, 33.0, 'storeroom', 0)
door(10.625, 21.0, 0.95, 'entrance')
door(7.25, 21.9, 0.8, 'room')   # living
door(7.25, 25.7, 0.8, 'room')   # bed1
door(7.25, 29.5, 0.8, 'room')   # bed2
door(7.25, 33.3, 0.8, 'room')   # bed3
door(8.45, 23.5, 0.8, 'room')   # kitchen
door(8.45, 27.0, 0.8, 'room')   # bath1
door(8.45, 29.9, 0.8, 'room')   # bath2
door(8.45, 33.0, 0.8, 'room')   # storage

# ================= UNIT 5 (region C west north) 3.5 rooms =================
# footprint u facade..10.625, v 35.4..46.3 ; shaft v39.99 u8.8..10.47
wall([(7.25, 35.4), (7.25, 46.3)], 0.1)
wall([(8.45, 37.4), (8.45, 46.3)], 0.1)
wall([(8.45, 37.4), (10.625, 37.4)], 0.1)
wall([(7.25, 39.0), (3.7, 39.0)], 0.1)            # living/bed1
wall([(7.25, 42.7), (3.7, 42.7)], 0.1)            # bed1/bed2
wall([(8.45, 39.99), (10.625, 39.99)], 0.24)      # kitchen/bath (shaft)
wall([(8.45, 42.6), (10.625, 42.6)], 0.1)         # bath/storage
lab(5.4, 37.2, 'living', 5)
lab(5.4, 40.8, 'bedroom', 5)
lab(5.4, 44.5, 'bedroom', 5)
lab(7.85, 41.5, 'corridor', 5)
lab(9.5, 38.6, 'kitchen', 5)
lab(9.5, 41.3, 'bathroom', 5)
lab(9.5, 44.5, 'storeroom', 5)
door(10.625, 36.4, 0.95, 'entrance')
door(7.25, 37.2, 0.8, 'room')
door(7.25, 40.8, 0.8, 'room')
door(7.25, 44.5, 0.8, 'room')
door(8.45, 38.6, 0.8, 'room')
door(8.45, 41.3, 0.8, 'room')
door(8.45, 44.5, 0.8, 'room')

# ================= UNIT 6 (region B west) 3.5 rooms =================
# footprint u 1.9..10.625, v 12.08..19.765
wall([(6.0, 12.08), (6.0, 19.765)], 0.1)          # west rooms / hall
wall([(7.5, 14.0), (7.5, 19.765)], 0.1)           # hall / kitchen+bath
wall([(7.5, 14.0), (10.625, 14.0)], 0.1)          # vestibule north
wall([(6.0, 14.65), (1.9, 14.65)], 0.1)           # living/bed1
wall([(6.0, 17.25), (1.9, 17.25)], 0.1)           # bed1/bed2
wall([(7.5, 17.05), (10.625, 17.05)], 0.1)        # kitchen/bath
lab(3.9, 13.3, 'living', 6)
lab(3.9, 15.9, 'bedroom', 6)
lab(3.9, 18.5, 'bedroom', 6)
lab(6.7, 16.5, 'corridor', 6)
lab(9.0, 15.5, 'kitchen', 6)
lab(9.0, 18.4, 'bathroom', 6)
door(10.625, 13.0, 0.95, 'entrance')
door(6.0, 13.3, 0.8, 'room')
door(6.0, 15.9, 0.8, 'room')
door(6.0, 18.5, 0.8, 'room')
door(7.5, 15.5, 0.8, 'room')
door(7.5, 18.4, 0.8, 'room')

# ================= UNIT 3 (region C east south) 2.5 rooms =================
# footprint u 12.075..16.1, v 20.07..33.88
wall([(12.075, 22.5), (16.1, 22.5)], 0.1)         # kitchen/living
wall([(12.075, 29.0), (16.1, 29.0)], 0.1)         # living/bed+bath
wall([(13.75, 29.0), (13.75, 33.88)], 0.1)        # bath/bed
wall([(12.075, 31.3), (13.75, 31.3)], 0.1)        # bath/storage
lab(14.0, 21.2, 'kitchen', 3)
lab(14.0, 25.7, 'living', 3)
lab(12.9, 30.1, 'bathroom', 3)
lab(12.9, 32.6, 'storeroom', 3)
lab(14.9, 31.5, 'bedroom', 3)
door(12.075, 25.7, 0.95, 'entrance')
door(14.0, 22.5, 0.8, 'room')
door(14.9, 29.0, 0.8, 'room')
door(12.9, 29.0, 0.8, 'room')
door(12.9, 31.3, 0.8, 'room')

# ================= UNIT 4 (region C east north) 1.5 rooms =================
# footprint u 12.075..16.1, v 36.77..47.07
wall([(12.075, 43.0), (16.1, 43.0)], 0.1)         # living/kitchen+bath
wall([(14.35, 43.0), (14.35, 47.07)], 0.1)        # kitchen/bath
lab(14.0, 39.8, 'living', 4)
lab(13.2, 45.0, 'kitchen', 4)
lab(15.2, 45.0, 'bathroom', 4)
door(12.075, 39.8, 0.95, 'entrance')
door(13.2, 43.0, 0.8, 'room')
door(15.2, 43.0, 0.8, 'room')

# ================= UNIT 1 (south block west + west strip) 3.5 rooms =================
# south u 0.25..7.5 v 0.25..8.75 ; weststrip u 0.25..4.61 v 8.95..12.08
wall([(0.25, 5.95), (7.5, 5.95)], 0.1)            # bed1/living
wall([(3.65, 0.25), (3.65, 5.95)], 0.1)           # bed1/kitchen+bath+hall
wall([(3.65, 3.45), (7.5, 3.45)], 0.1)            # kitchen/hall+bath
wall([(5.55, 3.45), (5.55, 5.95)], 0.1)           # hall/bath
lab(1.9, 3.0, 'bedroom', 1)
lab(5.5, 1.8, 'kitchen', 1)
lab(4.6, 4.7, 'corridor', 1)
lab(6.5, 4.7, 'bathroom', 1)
lab(3.9, 7.3, 'living', 1)
lab(2.4, 10.5, 'bedroom', 1)
door(6.0, 8.85, 0.95, 'entrance')   # stair S south face into living
door(1.9, 5.95, 0.8, 'room')        # bed1
door(4.6, 5.95, 0.8, 'room')        # hall->living
door(6.5, 5.95, 0.8, 'room')        # bath
door(4.6, 3.45, 0.8, 'room')        # kitchen
door(2.4, 8.85, 0.8, 'room')        # bed2 (weststrip)

# ================= UNIT 2 (south block east + east strip + regionB east) 4.5 =================
wall([(7.7, 4.05), (16.65, 4.05)], 0.1)           # beds / upper
wall([(10.65, 0.25), (10.65, 4.05)], 0.1)         # bedA/bedB
wall([(13.65, 0.25), (13.65, 4.05)], 0.1)         # bedB/bedC
wall([(10.95, 4.05), (10.95, 8.75)], 0.1)         # service / living
wall([(7.7, 5.35), (10.95, 5.35)], 0.1)           # hall / kitchen+bath2
wall([(9.35, 5.35), (9.35, 8.75)], 0.1)           # kitchen / bath2
wall([(12.075, 15.95), (15.0, 15.95)], 0.1)       # regB hall / bath1
wall([(12.075, 17.85), (15.0, 17.85)], 0.1)       # bath1 / storage
lab(9.1, 2.1, 'bedroom', 2)
lab(12.1, 2.1, 'bedroom', 2)
lab(15.1, 2.1, 'bedroom', 2)
lab(13.8, 6.4, 'living', 2)
lab(9.3, 4.7, 'corridor', 2)
lab(8.5, 7.0, 'kitchen', 2)
lab(10.1, 7.0, 'bathroom', 2)
lab(14.5, 10.4, 'corridor', 2)
lab(13.5, 13.9, 'corridor', 2)
lab(13.5, 16.9, 'bathroom', 2)
lab(13.5, 18.9, 'storeroom', 2)
door(12.27, 10.4, 0.95, 'entrance')
door(13.8, 8.85, 0.8, 'room')
door(15.1, 4.05, 0.8, 'room')
door(12.1, 4.05, 0.8, 'room')
door(9.1, 4.05, 0.8, 'room')
door(10.95, 4.7, 0.8, 'room')
door(8.5, 5.35, 0.8, 'room')
door(10.1, 5.35, 0.8, 'room')
door(13.5, 12.08, 0.8, 'room')
door(13.5, 15.95, 0.8, 'room')
door(13.5, 17.85, 0.8, 'room')

# ---- output ----
walls = [{'path': [list(to_xy(p)) for p in pts], 'thickness': t} for pts, t in W]
labels = []
for uv, t, u in L:
    d = {'at': list(to_xy(uv)), 'type': t}
    if u is not None:
        d['unit'] = u
    labels.append(d)
doors = [{'at': list(to_xy(uv)), 'width': w, 'kind': k} for uv, w, k in D]
out = {'facade': FACADE, 'walls': walls, 'labels': labels, 'doors': doors}
json.dump(out, open('layout.json', 'w'), indent=1)

spaces, comps, wu = build(W, L, D)
report(spaces)
print('n comps', len(comps), 'unlabeled', sum(1 for c in comps if not any(s['poly'] is not None and s['poly'].equals(c) for s in spaces)))
print('total labeled', sum(s['area'] for s in spaces))
