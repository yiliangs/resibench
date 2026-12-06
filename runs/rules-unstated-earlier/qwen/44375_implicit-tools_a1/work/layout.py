import json

W = []
def wall(path, t):
    W.append({"path": [[round(x,2), round(y,2)] for x,y in path], "thickness": t})
L = []
def lab(x, y, t, u=None):
    d = {"at": [round(x,2), round(y,2)], "type": t}
    if u is not None: d["unit"] = u
    L.append(d)
D = []
def door(x, y, w, k):
    D.append({"at": [round(x,2), round(y,2)], "width": w, "kind": k})

FAC = 0.3
# ---- lower public corridor (horizontal, y 7.9-9.6) ----
wall([(2.0,7.9),(14.6,7.9)], 0.15)
wall([(2.0,9.6),(14.6,9.6)], 0.15)
wall([(14.5,7.8),(14.5,9.7)], 0.2)
door(14.5,8.8,0.9,'room')          # corridor -> staircase
lab(8.0,8.75,'corridor')
# ---- lower divider + top + unit3 east ----
wall([(8.85,9.6),(8.85,24.4)], 0.2)
wall([(2.0,24.3),(14.6,24.3)], 0.2)
wall([(14.4,9.6),(14.4,24.4)], 0.2)
# ---- unit2 (bottom, 4.5, 93) ----
wall([(6.4,0.0),(6.4,7.9)], 0.12)
wall([(2.0,4.1),(6.4,4.1)], 0.12)
wall([(6.4,5.0),(12.0,5.0)], 0.12)
wall([(12.0,0.0),(12.0,7.9)], 0.12)
wall([(12.0,3.0),(16.5,3.0)], 0.12)
wall([(9.0,5.0),(9.0,7.9)], 0.12)
lab(4.4,2.2,'bedroom',2); lab(4.4,6.0,'bedroom',2)
lab(9.2,2.6,'living',2); lab(14.0,1.6,'kitchen',2); lab(14.0,5.5,'bedroom',2)
lab(7.7,6.4,'bathroom',2); lab(10.5,6.4,'corridor',2)
door(10.5,7.9,1.0,'entrance')
door(10.5,5.0,0.8,'room'); door(9.0,6.4,0.8,'room'); door(12.0,6.4,0.8,'room')
door(12.0,1.5,0.8,'room'); door(6.4,2.0,0.8,'room'); door(6.4,4.5,0.8,'room')
# ---- unit1 (lower-left above corridor, 3.5, 75) ----
wall([(2.0,17.0),(8.85,17.0)], 0.12)
wall([(5.9,17.0),(5.9,24.4)], 0.12)
wall([(5.9,18.6),(8.85,18.6)], 0.12)
wall([(5.9,22.0),(8.85,22.0)], 0.12)
wall([(6.5,9.6),(6.5,12.6)], 0.0)
wall([(6.5,12.6),(8.85,12.6)], 0.0)
lab(4.5,13.5,'living',1); lab(7.6,11.2,'kitchen',1)
lab(4.3,20.5,'bedroom',1); lab(7.4,17.8,'corridor',1); lab(7.4,20.3,'bedroom',1)
lab(7.4,23.1,'bathroom',1)
door(7.5,9.6,1.0,'entrance')
door(4.3,17.0,0.8,'room'); door(7.4,17.0,0.8,'room'); door(7.4,18.6,0.8,'room'); door(7.4,22.0,0.8,'room')
# ---- unit3 (lower-right above corridor, 3.5, 75) ----
wall([(8.85,16.0),(14.4,16.0)], 0.12)
wall([(11.7,16.0),(11.7,24.4)], 0.12)
wall([(11.7,20.5),(14.4,20.5)], 0.12)
wall([(11.7,22.3),(14.4,22.3)], 0.12)
wall([(12.0,9.6),(12.0,12.6)], 0.0)
wall([(12.0,12.6),(14.4,12.6)], 0.0)
lab(10.6,13.0,'living',3); lab(13.2,11.2,'kitchen',3)
lab(10.4,20.0,'bedroom',3); lab(13.0,18.2,'bedroom',3)
lab(13.0,21.4,'bathroom',3); lab(13.0,23.2,'storeroom',3)
door(10.6,9.6,1.0,'entrance')
door(10.4,16.0,0.8,'room'); door(13.0,16.0,0.8,'room'); door(13.0,20.5,0.8,'room'); door(13.0,22.3,0.8,'room')
# ---- lobby / lift passage ----
wall([(0.0,27.6),(6.07,27.9),(13.17,27.46),(13.4,27.46)], 0.2)
wall([(5.85,24.2),(5.85,26.5)], 0.2)
wall([(6.0,26.4),(6.0,28.0)], 0.2)
door(5.85,25.3,0.9,'room')         # elevator
door(6.0,27.2,0.9,'room')          # lobby -> staircase
door(4.0,27.8,1.0,'entrance')      # unit0 -> lobby
lab(3.0,26.0,'corridor')
# ---- unit0 (upper-lower band, 4.5, 87) ----
wall([(13.17,27.46),(13.44,31.77),(12.35,31.83),(12.57,35.34)], 0.2)
wall([(0.0,31.6),(13.6,31.6)], 0.12)
wall([(4.3,31.6),(4.3,35.4)], 0.12)
wall([(8.3,31.6),(8.3,35.4)], 0.12)
wall([(10.6,27.4),(10.6,31.6)], 0.12)
wall([(8.3,27.4),(8.3,31.6)], 0.0)
lab(3.5,29.7,'living',0); lab(9.4,29.7,'kitchen',0); lab(11.9,29.7,'bathroom',0)
lab(2.3,33.4,'bedroom',0); lab(6.3,33.4,'bedroom',0); lab(10.6,33.4,'bedroom',0)
door(9.5,31.6,0.8,'room'); door(10.6,29.5,0.8,'room'); door(2.3,31.6,0.8,'room'); door(6.3,31.6,0.8,'room')
# ---- unit0/4 divider on core top + unit4 entrance from stair ----
wall([(0.0,35.3),(12.57,35.3),(12.57,35.34),(14.85,35.34)], 0.2)
door(13.0,35.34,1.0,'entrance')    # unit4 -> staircase
# ---- unit4 (upper top, 4.5, 86) + balcony ----
wall([(11.0,38.3),(11.0,44.2)], 0.15)
wall([(11.0,38.3),(15.0,38.3)], 0.15)
wall([(11.0,35.3),(11.0,38.3)], 0.12)
wall([(0.0,40.2),(7.0,40.2)], 0.12)
wall([(4.2,40.2),(4.2,44.2)], 0.12)
wall([(7.0,37.3),(7.0,44.2)], 0.12)
wall([(7.0,40.2),(11.0,40.2)], 0.12)
wall([(8.6,40.2),(8.6,44.2)], 0.12)
wall([(7.0,37.3),(11.0,37.3)], 0.12)
wall([(7.0,35.3),(7.0,37.3)], 0.12)
wall([(0.0,37.3),(7.0,37.3)], 0.0)
lab(3.5,38.8,'living',4); lab(3.5,36.3,'dining',4); lab(9.0,36.3,'kitchen',4)
lab(12.8,37.0,'corridor',4); lab(2.4,42.0,'bedroom',4); lab(5.5,42.0,'bedroom',4)
lab(9.0,38.8,'bedroom',4); lab(7.8,42.0,'bathroom',4); lab(9.8,42.0,'storeroom',4)
lab(12.8,41.5,'balcony',4)
door(11.0,36.3,0.8,'room'); door(7.0,36.3,0.8,'room'); door(8.6,37.3,0.8,'room')
door(7.0,38.8,0.8,'room'); door(7.8,40.2,0.8,'room'); door(8.6,42.0,0.8,'room')
door(2.2,40.2,0.8,'room'); door(5.4,40.2,0.8,'room'); door(11.0,39.7,0.9,'room')

layout = {"facade": FAC, "walls": W, "labels": L, "doors": D}
json.dump(layout, open('/home/agent/work/layout.json','w'), indent=1)
print('walls', len(W), 'labels', len(L), 'doors', len(D))
