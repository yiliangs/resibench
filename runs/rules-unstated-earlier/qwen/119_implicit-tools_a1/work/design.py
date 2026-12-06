import json, floorlib as F, raster

WALLS = []
LABELS = []
DOORS = []
def wall(path, t=0.12):
    WALLS.append({"path": [[round(x,2),round(y,2)] for x,y in path], "thickness": t})
def lab(x, y, typ, unit=None):
    d = {"at": [round(x,2),round(y,2)], "type": typ}
    if unit is not None: d["unit"] = unit
    LABELS.append(d)
def door(x, y, w=0.9, kind="room"):
    DOORS.append({"at": [round(x,2),round(y,2)], "width": w, "kind": kind})

FAC = 0.3
DEM = 0.2
INT = 0.12

# ================= WING B (middle band) units 3 (west) & 5 (east) =================
wall([(20.0,4.0),(20.0,20.5)], DEM)      # west -> landing2
wall([(35.8,0.0),(35.8,15.5)], DEM)      # east -> landing1
wall([(28.0,1.5),(28.0,18.5)], DEM)      # between unit3 & unit5

# ---- unit 3 (x20.0-28.0) net 104, 4.5 ----
wall([(20.0,11.5),(28.0,11.5)], INT)     # south zone / corridor
wall([(20.0,13.0),(28.0,13.0)], INT)     # corridor / north zone
wall([(22.6,13.0),(22.6,20.5)], INT)     # bed1/bed2
wall([(25.6,13.0),(25.6,20.5)], INT)     # bed2/bed3
wall([(23.5,2.0),(23.5,11.5)], INT)      # living/kitchen
wall([(26.0,2.0),(26.0,11.5)], INT)      # kitchen/bath+store
wall([(26.0,8.2),(28.0,8.2)], INT)       # bath/store
lab(21.6,8.2,'living',3)
lab(24.7,9.5,'kitchen',3)
lab(27.0,9.8,'bathroom',3)
lab(27.0,6.5,'storeroom',3)
lab(23.5,12.2,'corridor',3)
lab(21.3,16.0,'bedroom',3)
lab(24.1,16.0,'bedroom',3)
lab(26.8,15.6,'bedroom',3)
door(20.0,14.5,1.0,'entrance')
door(21.4,11.5,0.9)
door(24.7,11.5,0.9)
door(27.0,11.5,0.8)
door(21.3,13.0,0.9)
door(24.1,13.0,0.9)
door(26.8,13.0,0.9)

# ---- unit 5 (x28.0-35.8) net 99, 4.5 ----
wall([(28.0,9.5),(35.8,9.5)], INT)
wall([(28.0,11.0),(35.8,11.0)], INT)
wall([(30.4,11.0),(30.4,17.5)], INT)
wall([(33.0,11.0),(33.0,17.5)], INT)
wall([(32.0,0.0),(32.0,9.5)], INT)
wall([(34.0,0.0),(34.0,9.5)], INT)
wall([(34.0,6.4),(35.8,6.4)], INT)
lab(30.0,6.5,'living',5)
lab(33.0,7.8,'kitchen',5)
lab(34.9,8.0,'bathroom',5)
lab(34.9,4.5,'storeroom',5)
lab(32.0,10.2,'corridor',5)
lab(29.2,13.5,'bedroom',5)
lab(31.7,13.3,'bedroom',5)
lab(34.4,13.0,'bedroom',5)
door(35.8,10.2,1.0,'entrance')
door(30.0,9.5,0.9)
door(33.0,9.5,0.9)
door(34.9,9.5,0.8)
door(29.2,11.0,0.9)
door(31.7,11.0,0.9)
door(34.4,11.0,0.9)

# ================= WING C (right chevron) units 0 (west) & 2 (east) =================
wall([(45.85,0.0),(45.85,19.5)], DEM)      # unit0 / unit2
# landing1 envelope walls (public side of cores)
wall([(36.85,0.0),(36.85,14.6)], DEM)    # west arm east / cores west
wall([(36.84,7.04),(39.13,7.04)], DEM)   # elev1 south
wall([(39.13,7.04),(39.13,9.44)], DEM)   # elev1 east
wall([(39.13,9.44),(39.71,9.12),(37.28,9.61)], DEM)  # stair1 south
# unit0 hall / south strip / landing pocket
wall([(36.85,5.5),(45.85,5.5)], INT)      # south strip north
wall([(36.85,7.0),(42.0,7.0)], INT)      # hall north (landing pocket side)
wall([(42.0,7.0),(42.0,16.5)], DEM)      # unit0 east-strip west (stair1 east face)
wall([(42.0,7.0),(45.85,7.0)], INT)       # hall north (living side)
# public corridor stair1 -> unit2
wall([(42.0,11.0),(45.85,11.0)], INT)
wall([(42.0,12.4),(45.85,12.4)], INT)
wall([(42.0,14.3),(45.85,14.3)], INT)     # bath / store
# unit0 south strip dividers
wall([(40.3,0.0),(40.3,5.5)], INT)
wall([(43.4,0.0),(43.4,5.5)], INT)
lab(39.0,6.2,'corridor',0)         # unit0 hall
lab(38.5,2.8,'bedroom',0)
lab(41.8,2.8,'bedroom',0)
lab(44.6,2.8,'kitchen',0)
lab(44.0,9.0,'living',0)
lab(44.0,13.3,'bathroom',0)
lab(44.0,15.3,'storeroom',0)
lab(36.3,10.5,'corridor')          # landing1 west arm
lab(39.5,8.5,'corridor')           # landing1 pocket
lab(43.7,11.7,'corridor')          # public corridor
door(39.0,7.0,1.0,'entrance')      # unit0 hall -> landing1
door(38.5,5.5,0.9)                 # hall->bed1
door(41.8,5.5,0.9)                 # hall->bed2
door(44.6,5.5,0.9)                 # hall->kitchen
door(44.0,7.0,0.9)                 # hall->living
door(44.0,11.0,0.9)                # living->corridor
door(44.0,12.4,0.8)                # corridor->bath
door(45.0,12.4,0.8)                # corridor->store
door(36.95,10.5,1.0,'room')        # landing1 -> stair1 west
door(38.0,7.04,0.9,'room')         # landing1 -> elevator1
door(42.05,11.7,1.0,'room')        # corridor -> stair1 east
# ---- unit 2 (east of 45.85) net 82, 3.5 ----
wall([(45.85,9.0),(55.0,9.0)], INT)      # north / south zone
wall([(45.85,11.0),(49.0,11.0)], INT)    # north hall / bed1
wall([(49.0,9.0),(49.0,19.5)], INT)     # bed1 / living
wall([(48.0,0.0),(48.0,9.0)], INT)      # south: bed2 / kitchen
wall([(52.0,0.0),(52.0,9.0)], INT)      # east tip store
wall([(47.5,11.0),(47.5,13.5)], INT)    # internal bath east
wall([(45.85,13.5),(47.5,13.5)], INT)    # internal bath north
# ring wall hugging the shaft (clipped to facade)
_sh = [g for t, g in F.CORES if t == 'shaft' and g.bounds[0] > 50][0]
wall(list(_sh.buffer(0.18).exterior.coords), INT)
lab(47.0,10.0,'corridor',2)        # unit2 north hall
lab(48.0,14.5,'bedroom',2)
lab(50.5,10.5,'living',2)
lab(46.7,12.2,'bathroom',2)
lab(47.0,5.0,'bedroom',2)
lab(50.0,6.0,'kitchen',2)
lab(53.5,7.5,'storeroom',2)
door(45.85,10.0,1.0,'entrance')      # unit2 hall -> public corridor
door(48.0,11.0,0.9)                 # hall->bed1
door(49.2,10.0,0.9)                 # hall->living
door(46.7,11.0,0.8)                 # hall->bath
door(47.0,9.0,0.9)                  # hall->bed2
door(48.5,9.0,0.9)                  # hall->kitchen
door(52.0,7.0,0.8)                  # kitchen->store tip
# ================= WING A (left wing) units 1 (north) & 4 (south) =================
wall([(-1,18.2),(11.0,18.2)], DEM)      # unit1 / unit4
# landing2 envelope
wall([(11.86,13.6),(20.0,13.6)], DEM)    # pocket south
wall([(11.86,13.6),(11.86,15.51)], DEM)  # pocket west
wall([(11.0,15.5),(11.0,18.2)], DEM)     # west arm west
wall([(11.0,18.2),(13.6,18.2)], DEM)     # west arm north / bath south
wall([(11.86,15.51),(14.52,15.51)], DEM) # elev2 south
wall([(14.52,15.51),(14.84,16.39),(17.81,15.79)], DEM)  # stair2 south
wall([(18.86,15.8),(18.86,21.5)], DEM)   # stair2 east / unit1 hall
wall([(18.86,15.8),(20.0,15.8)], DEM)    # pocket north east / hall south
lab(15.0,14.6,'corridor')           # landing2 pocket
lab(11.4,16.8,'corridor')           # landing2 west arm
door(19.4,15.8,1.0,'entrance')      # unit1 -> landing2 (east strip)
door(16.3,16.0,1.0,'room')          # landing2 -> stair2
door(13.0,15.51,0.9,'room')         # landing2 -> elev2
# ---- unit 1 (north) net 106, 4.5 ----
wall([(-1,22.0),(13.6,22.0)], INT)
wall([(-1,26.0),(15.0,26.0)], INT)
wall([(6.0,26.0),(13.0,26.0)], INT)
wall([(6.0,27.5),(13.0,27.5)], INT)
wall([(6.0,18.2),(6.0,30.0)], INT)
wall([(11.0,18.2),(11.0,22.0)], INT)
wall([(13.6,18.2),(13.6,26.0)], INT)
wall([(13.61,18.3),(14.77,19.07),(14.9,19.15),(14.95,19.19)], DEM)
wall([(13.6,21.5),(18.86,21.5)], INT)
_sh2=[g for t,g in F.CORES if t=='shaft' and 16<g.bounds[0]<17.2 and g.bounds[1]>21]
for g in _sh2: wall(list(g.buffer(0.3).exterior.coords), INT)
lab(19.4,18.5,'storeroom',1)        # east strip store
lab(14.2,19.6,'storeroom',1)        # store2 by stair west
lab(3.5,20.0,'bedroom',1)
lab(8.5,20.0,'bedroom',1)
lab(12.3,19.8,'bathroom',1)
lab(3.5,24.0,'kitchen',1)
lab(9.5,24.0,'living',1)
lab(9.5,26.7,'bedroom',1)
lab(14.8,23.5,'storeroom',1)
door(14.0,19.6,1.0,'entrance')      # unit1 -> stair2 west face
door(13.6,19.6,0.8)                 # store2->bath
door(12.3,22.0,0.8)                 # bath->living
door(9.5,22.0,0.9)                  # living->bed2
door(6.0,20.0,0.9)                  # bed2->bed1
door(3.5,22.0,0.9)                  # kitchen->bed1
door(9.5,26.0,0.9)                  # living->bed3
door(13.6,23.5,0.8)                 # living->store
door(18.9,18.5,0.9,'room')          # stair2 east -> east store
# ---- unit 4 (south) net 100, 4.5 ----
wall([(-1,11.0),(20.0,11.0)], INT)
wall([(-1,14.5),(13.0,14.5)], INT)
wall([(9.0,11.0),(9.0,18.2)], INT)
wall([(11.0,14.5),(11.0,18.2)], INT)
wall([(13.0,5.0),(13.0,18.2)], INT)
wall([(16.0,11.0),(16.0,13.6)], INT)
wall([(18.0,11.0),(18.0,13.6)], INT)
lab(16.5,8.0,'living',4)
lab(11.0,8.0,'kitchen',4)
lab(11.0,12.7,'bedroom',4)
lab(8.0,12.7,'bedroom',4)
lab(6.5,16.3,'bedroom',4)
lab(10.0,16.3,'storeroom',4)
lab(14.5,12.3,'corridor',4)
lab(17.0,12.3,'bathroom',4)
lab(19.0,12.3,'storeroom',4)
door(14.5,13.6,1.0,'entrance')      # unit4 -> landing2
door(14.5,11.0,0.9)                 # hall->living
door(13.0,12.5,0.9)                 # hall->bed3
door(16.0,12.3,0.8)                 # hall->bath
door(18.0,12.3,0.8)                 # hall->store
door(9.0,12.5,0.9)                  # bed3->bed2
door(7.0,14.5,0.9)                  # bed2->bed1
door(10.0,14.5,0.8)                 # bed3->store2
door(11.0,11.0,0.9)                 # kitchen->bed3
def clip_path(path):
    from shapely.geometry import LineString, MultiLineString
    ls = LineString(path)
    inter = ls.intersection(F.OUTLINE)
    if inter.is_empty:
        return path
    if isinstance(inter, MultiLineString):
        inter = max(inter.geoms, key=lambda g: g.length)
    if inter.geom_type != 'LineString' or inter.length < 1e-6:
        return path
    return [[round(x,2),round(y,2)] for x,y in inter.coords]

def dump():
    walls = [{"path": clip_path(w["path"]), "thickness": w["thickness"]} for w in WALLS]
    layout = {"facade": FAC, "walls": walls, "labels": LABELS, "doors": DOORS}
    json.dump(layout, open('/home/agent/work/layout.json','w'), indent=1)
    return layout

if __name__ == '__main__':
    layout = dump()
    rep, inner, spaces, ls = F.check(layout, verbose=False)
    print('totals', rep.get('totals'))
    print('problems', rep['problems'])
    print('unlabeled', rep['unlabeled'][:10])
    for u in sorted(rep['units'], key=lambda v:(v is None, v)):
        print('unit', u, rep['units'][u])
    raster.render_png(layout, '/home/agent/work/plan.png')
