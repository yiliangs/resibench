import json, math
from shapely.geometry import Point
from geom import D, OUT, CORES
from frame import to_st, to_xy
from build import Layout, report, regions
from design import global_walls, get_zones, Rooms, COR_S, COR_N, COR_W, COR_E, W12, W23
import geom

FR = 5.40
HR = 6.80
N  = 9.83

def build_all():
    zones, glay = get_zones()
    L = global_walls()
    R = Rooms(zones)
    a = R.add
    # ---------------- unit 1 : west south, 5.5 Zi, 134 ----------------
    a(1,'u1_liv','living', -0.5,-0.5, 4.00,FR)
    a(1,'u1_b1','bedroom', 4.00,-0.5, 6.98,FR)
    a(1,'u1_b2','bedroom', 6.98,-0.5, 9.95,FR)
    a(1,'u1_b3','bedroom', 9.95,-0.5, 12.93,FR)
    a(1,'u1_b4','bedroom', 12.93,-0.5, 16.80,FR)
    a(1,'u1_log','balcony', -0.5,FR, 3.00,N)
    a(1,'u1_kit','kitchen', 3.00,FR, 5.00,N)
    a(1,'u1_hall','corridor', 5.00,FR, 16.80,HR)
    a(1,'u1_ba1','bathroom', 5.00,HR, 7.40,N)
    a(1,'u1_wc','bathroom', 7.40,HR, 9.20,N)
    a(1,'u1_st1','storeroom', 9.20,HR, 11.00,N)
    a(1,'u1_ent','corridor', 11.00,HR, 12.40,N)
    a(1,'u1_ba2','bathroom', 12.40,HR, 14.60,N)
    a(1,'u1_st2','storeroom', 14.60,HR, 16.80,N)
    R.merge('u1_hall','u1_ent')
    R.openplan('u1_liv','u1_kit')
    # ---------------- unit 4 : west middle, 4.5 Zi, 126 ----------------
    a(4,'u4_liv','living', 19.20,-0.5, 21.30,FR)
    a(4,'u4_liv2','living', 16.80,3.20, 19.20,FR)
    a(4,'u4_log','balcony', 16.80,-0.5, 19.20,3.20)
    a(4,'u4_b1','bedroom', 21.30,-0.5, 24.60,FR)
    a(4,'u4_b2','bedroom', 24.60,-0.5, 27.90,FR)
    a(4,'u4_b3','bedroom', 27.90,-0.5, 31.80,FR)
    a(4,'u4_kit','kitchen', 16.80,FR, 19.60,N)
    a(4,'u4_hall','corridor', 19.60,FR, 31.80,HR)
    a(4,'u4_ba1','bathroom', 19.60,HR, 22.00,N)
    a(4,'u4_wc','bathroom', 22.00,HR, 23.80,N)
    a(4,'u4_st1','storeroom', 23.80,HR, 26.00,N)
    a(4,'u4_ent','corridor', 26.00,HR, 27.40,N)
    a(4,'u4_ba2','bathroom', 27.40,HR, 30.00,N)
    a(4,'u4_st2','storeroom', 30.00,HR, 31.80,N)
    R.merge('u4_hall','u4_ent'); R.merge('u4_liv','u4_liv2')
    R.openplan('u4_liv','u4_kit')
    # ---------------- unit 0 : west north, 2.5 Zi, 71 ----------------
    a(0,'u0_liv','living', 35.00,-0.5, 42.5,6.00)
    a(0,'u0_b1','bedroom', 31.80,3.40, 35.00,6.00)
    a(0,'u0_b1b','bedroom', 33.80,-0.5, 35.00,3.40)
    a(0,'u0_log','balcony', 31.80,-0.5, 33.80,3.40)
    a(0,'u0_ent2','corridor', 31.80,6.00, 33.00,N)
    a(0,'u0_kit','kitchen', 33.00,6.00, 34.60,N)
    a(0,'u0_hall','corridor', 34.60,6.00, 42.5,7.40)
    a(0,'u0_ba1','bathroom', 34.60,7.40, 37.00,N)
    a(0,'u0_st1','storeroom', 37.00,7.40, 38.80,N)
    a(0,'u0_st2','storeroom', 38.80,7.40, 42.5,N)
    R.merge('u0_b1','u0_b1b')
    R.openplan('u0_ent2','u0_kit')
    R.openplan('u0_kit','u0_hall')
    # ---------------- unit 3 : south east, 3.5 Zi, 96 ----------------
    a(3,'u3_b2','bedroom', -0.5,9.83, 4.60,13.60)
    a(3,'u3_h1','corridor', 4.60,9.83, 9.45,11.33)
    a(3,'u3_ba1','bathroom', 4.60,11.33, 6.20,13.60)
    a(3,'u3_st1','storeroom', 6.20,11.33, 8.05,13.60)
    a(3,'u3_h2','corridor', 8.05,11.33, 9.45,16.00)
    a(3,'u3_h3','corridor', 7.00,13.60, 8.05,16.00)
    a(3,'u3_kit','kitchen', -0.5,13.60, 4.30,17.90)
    a(3,'u3_st2','storeroom', 4.30,13.60, 7.00,16.00)
    a(3,'u3_kit2','kitchen', 4.30,16.00, 6.20,17.90)
    a(3,'u3_liv','living', 3.00,17.90, 7.60,24.5)
    a(3,'u3_liv2','living', 6.20,16.00, 8.05,17.90)
    a(3,'u3_ba2','bathroom', 8.05,16.00, 11.20,17.90)
    a(3,'u3_b1','bedroom', 7.60,17.90, 11.20,20.20)
    a(3,'u3_b1b','bedroom', 7.60,20.20, 8.80,24.5)
    a(3,'u3_log','balcony', 8.80,20.20, 11.20,24.5)
    R.merge('u3_h1','u3_h2'); R.merge('u3_h2','u3_h3')
    R.merge('u3_liv','u3_liv2'); R.merge('u3_kit','u3_kit2'); R.merge('u3_b1','u3_b1b')
    R.openplan('u3_kit','u3_liv')
    # ---------------- unit 2 : middle east, 3.5 Zi, 98 ----------------
    a(2,'u2_liv','living', 14.05,15.60, 18.60,18.60)
    a(2,'u2_liv2','living', 17.00,18.60, 18.60,22.0)
    a(2,'u2_log','balcony', 14.05,18.60, 17.00,22.0)
    a(2,'u2_kit','kitchen', 18.60,15.60, 21.10,22.0)
    a(2,'u2_b1','bedroom', 21.10,15.60, 23.90,22.0)
    a(2,'u2_b2','bedroom', 23.90,15.60, 27.00,22.0)
    a(2,'u2_hall','corridor', 14.05,14.20, 27.00,15.60)
    a(2,'u2_ba1','bathroom', 14.05,11.33, 16.45,14.20)
    a(2,'u2_wc','bathroom', 16.45,11.33, 18.25,14.20)
    a(2,'u2_ent','corridor', 18.25,11.33, 19.65,14.20)
    a(2,'u2_st1','storeroom', 19.65,11.33, 21.85,14.20)
    a(2,'u2_ba2','bathroom', 21.85,11.33, 24.25,14.20)
    a(2,'u2_st2','storeroom', 24.25,11.33, 27.60,14.20)
    R.merge('u2_hall','u2_ent'); R.merge('u2_liv','u2_liv2')
    R.openplan('u2_liv','u2_kit')
    # ---------------- unit 5 : north east, 2.5 Zi, 72 ----------------
    a(5,'u5_hA','corridor', 33.60,9.83, 35.00,15.30)
    a(5,'u5_hB','corridor', 35.00,13.90, 40.50,15.30)
    a(5,'u5_kit','kitchen', 35.00,9.83, 37.00,13.90)
    a(5,'u5_b1','bedroom', 37.00,9.83, 40.50,13.90)
    a(5,'u5_st2','storeroom', 32.20,15.30, 33.60,18.40)
    a(5,'u5_ba1','bathroom', 33.60,15.30, 35.00,18.40)
    a(5,'u5_st1','storeroom', 35.00,15.30, 36.40,18.00)
    a(5,'u5_liv','living', 36.40,15.30, 40.50,22.5)
    a(5,'u5_liv3','living', 35.00,18.00, 36.40,22.5)
    a(5,'u5_liv2','living', 32.20,18.40, 35.00,22.5)
    a(5,'u5_log','balcony', 29.40,15.30, 32.20,22.5)
    R.merge('u5_hA','u5_hB'); R.merge('u5_liv','u5_liv2'); R.merge('u5_liv','u5_liv3'); R.merge('u5_liv2','u5_liv3')
    R.openplan('u5_kit','u5_hA')
    R.emit(L)
    lab = [
      (1,'u1_liv',(2.0,2.5)), (1,'u1_b1',(5.5,2.5)), (1,'u1_b2',(8.5,2.5)),
      (1,'u1_b3',(11.4,2.5)), (1,'u1_b4',(14.8,2.5)), (1,'u1_log',(1.5,7.5)),
      (1,'u1_kit',(4.0,7.5)),
      (1,'u1_hall',(13.0,6.1)), (1,'u1_ba1',(6.2,8.3)), (1,'u1_wc',(8.3,8.3)),
      (1,'u1_st1',(10.1,8.3)), (1,'u1_ba2',(13.5,8.3)), (1,'u1_st2',(15.7,8.3)),
      (4,'u4_liv',(20.2,2.5)), (4,'u4_b1',(23.0,2.5)), (4,'u4_b2',(26.2,2.5)),
      (4,'u4_b3',(29.8,2.5)), (4,'u4_log',(18.0,1.5)), (4,'u4_kit',(18.2,7.5)),
      (4,'u4_hall',(24.0,6.1)),
      (4,'u4_ba1',(20.8,8.3)), (4,'u4_wc',(22.9,8.3)), (4,'u4_st1',(24.9,8.3)),
      (4,'u4_ba2',(28.7,8.3)), (4,'u4_st2',(30.9,8.3)),
      (0,'u0_liv',(38.0,2.5)), (0,'u0_b1',(33.4,4.6)), (0,'u0_log',(32.8,1.8)),
      (0,'u0_kit',(33.8,8.0)), (0,'u0_ent2',(32.4,8.5)), (0,'u0_st2',(39.4,8.5)),
      (0,'u0_hall',(37.0,6.1)), (0,'u0_ba1',(35.8,8.3)), (0,'u0_st1',(37.9,8.3)),
      (3,'u3_b2',(2.0,11.8)), (3,'u3_h1',(7.0,10.6)), (3,'u3_ba1',(5.4,12.4)),
      (3,'u3_st1',(7.1,12.4)), (3,'u3_kit',(2.0,15.7)), (3,'u3_st2',(5.5,14.8)),
      (3,'u3_ba2',(9.6,16.9)), (3,'u3_liv',(5.3,20.5)), (3,'u3_b1',(8.6,19.3)),
      (3,'u3_log',(10.0,22.3)),
      (2,'u2_liv',(16.3,17.0)), (2,'u2_kit',(19.8,18.0)), (2,'u2_b1',(22.5,18.0)),
      (2,'u2_b2',(25.4,18.0)), (2,'u2_log',(15.5,20.0)), (2,'u2_hall',(22.0,14.9)),
      (2,'u2_ba1',(15.2,12.8)),
      (2,'u2_wc',(17.3,12.8)), (2,'u2_st1',(20.7,12.8)), (2,'u2_ba2',(23.0,12.8)),
      (2,'u2_st2',(25.8,12.8)),
      (5,'u5_hA',(34.3,12.0)), (5,'u5_kit',(36.0,11.9)), (5,'u5_b1',(38.5,11.9)),
      (5,'u5_ba1',(34.3,16.8)), (5,'u5_st2',(32.9,16.8)), (5,'u5_liv',(37.0,17.5)), (5,'u5_st1',(35.7,16.6)), (5,'u5_log',(30.5,18.5)),
    ]
    for unit,name,pt in lab:
        r = [r for r in R.rects if r[1]==name][0]
        L.lab(pt[0],pt[1],r[2],unit)
    L.lab(20.0,10.6,'corridor')
    doors = [
      # entrances
      (11.7,N,1.0,'entrance'), (26.7,N,1.0,'entrance'), (32.4,N,1.0,'entrance'),
      (9.45,10.6,1.0,'entrance'), (18.95,11.33,1.0,'entrance'), (33.60,12.0,1.0,'entrance'),
      # unit 1
      (1.5,FR,0.9,'room'), (5.0,6.1,0.9,'room'), (5.5,FR,0.9,'room'), (8.5,FR,0.9,'room'),
      (11.4,FR,0.9,'room'), (14.8,FR,0.9,'room'),
      (6.2,HR,0.8,'room'), (8.3,HR,0.8,'room'), (10.1,HR,0.8,'room'),
      (13.5,HR,0.8,'room'), (15.7,HR,0.8,'room'),
      # unit 4
      (20.5,FR,0.9,'room'), (23.0,FR,0.9,'room'), (26.2,FR,0.9,'room'),
      (29.8,FR,0.9,'room'), (18.0,3.20,0.9,'room'),
      (20.8,HR,0.8,'room'), (22.9,HR,0.8,'room'), (24.9,HR,0.8,'room'),
      (28.7,HR,0.8,'room'), (30.9,HR,0.8,'room'),
      # unit 0
      (37.0,6.00,0.9,'room'), (34.8,6.00,0.9,'room'), (33.80,1.80,0.9,'room'),
      (35.8,7.40,0.8,'room'), (37.9,7.40,0.8,'room'), (39.4,7.40,0.8,'room'),
      # unit 3
      (4.60,10.6,0.9,'room'), (5.4,11.33,0.8,'room'), (7.1,11.33,0.8,'room'),
      (7.00,14.80,0.8,'room'), (7.3,16.00,0.9,'room'), (8.7,16.00,0.8,'room'),
      (7.60,19.5,0.9,'room'), (10.0,20.20,0.9,'room'),
      # unit 2
      (16.3,15.60,0.9,'room'), (22.5,15.60,0.9,'room'), (25.4,15.60,0.9,'room'),
      (15.5,18.60,0.9,'room'),
      (15.2,14.20,0.8,'room'), (17.3,14.20,0.8,'room'), (20.7,14.20,0.8,'room'),
      (23.0,14.20,0.8,'room'), (25.8,14.20,0.8,'room'),
      # unit 5
      (38.5,13.90,0.9,'room'), (37.5,15.30,0.9,'room'), (34.3,15.30,0.8,'room'),
      (32.20,20.0,0.9,'room'), (32.9,18.40,0.8,'room'), (35.7,15.30,0.8,'room'),
    ]
    for s,t,w,k in doors: L.door(s,t,w,k)
    lay = L.build()
    # stair doors: place on the core wall segments automatically
    add_stair_doors(lay)
    return lay, R

def add_stair_doors(lay):
    from shapely.geometry import LineString
    targets = [ (10.3,14.26), (31.3,14.5), (12.52,12.24), (28.45,11.40) ]
    for ts,tt in targets:
        best=None; bd=1e9
        for w in lay['walls']:
            if w['thickness']<=0: continue
            ls=LineString(w['path'])
            p=Point(to_xy((ts,tt)))
            d=ls.distance(p)
            if d<bd: bd=d; best=(ls,p)
        ls,p=best
        q=ls.interpolate(ls.project(p))
        st=to_st((q.x,q.y))
        lay['doors'].append({'at':[round(q.x,2),round(q.y,2)],'width':1.0,'kind':'room'})
        print('core door st', round(st[0],2), round(st[1],2), 'dist', round(bd,3))

if __name__ == '__main__':
    lay, R = build_all()
    for k,z in get_zones()[0].items(): print('zone',k,round(z.area,2))
    report(lay)
    json.dump(lay, open('/home/agent/work/layout.json','w'), indent=1)
    geom.render('/home/agent/work/layout.svg', lay)
