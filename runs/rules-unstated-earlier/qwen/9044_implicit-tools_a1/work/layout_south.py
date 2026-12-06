from geom import *

def build_south(b, YA=10.8, YB=19.5, CX=12.8, YS=28.06, logA=True, logC=True):
    T_DEM=0.2; T_PART=0.12; T_CORE=0.2; T_COR=0.15
    # ===== UNIT A (4.5 -> unit 4) =====
    b.hw(3.22, 6.63, 12.08, T_PART)            # cap / slab
    b.hw(7.31, 'L', 'R', T_PART)               # slab split
    b.vw(8.5, 3.22, YA, T_PART)                # hall left
    b.vw(9.8, 3.22, YA-1.0, T_PART)            # hall right (lower)
    b.hw(YA-1.0, 9.8, 'R', T_PART)             # hall arm bottom
    b.vw(13.0, 3.22, 7.31, T_PART)             # kitchen / bath
    b.hw(YA, 'L', 'R', T_DEM)                  # A/B
    b.lab(9.2, 1.6, 'bedroom', 4)              # cap bed1
    b.lab(4.5, 5.2, 'living', 4)
    b.lab(11.4, 5.2, 'kitchen', 4)
    b.lab(14.3, 5.2, 'bathroom', 4)
    b.lab(5.5, 8.6, 'bedroom', 4)              # bed2
    b.lab(12.5, 8.4, 'bedroom', 4)             # bed3
    b.lab(9.15, 6.0, 'corridor', 4)
    b.lab(13.0, YA-0.6, 'corridor', 4)
    b.door(14.7, YA, 1.0, 'entrance', (1,0))
    b.door(9.2, 3.22, 0.85, 'room', (1,0))
    b.door(8.5, 5.2, 0.9, 'room', (0,1))
    b.door(9.8, 5.2, 0.9, 'room', (0,1))
    b.door(13.0, 5.2, 0.8, 'room', (0,1))
    b.door(8.5, 8.6, 0.85, 'room', (0,1))
    b.door(9.15, 7.31, 0.9, 'room', (1,0))
    b.door(11.5, YA-1.0, 0.85, 'room', (1,0))
    # ===== public corridor S_below =====
    b.vw(CX, YA, 14.5, T_COR)
    b.door(14.6, 14.5, 0.95, 'room', (1,0))
    # ===== S_strip =====
    b.lab(16.4, 16.7, 'corridor')
    b.door(15.25, 16.7, 0.95, 'room', (0,1))
    # ===== UNIT B (2.5 -> unit 1) =====
    b.vw(8.0, YA, 14.5, T_PART)                # bedroom/kitchen
    b.vw(11.0, YA, 14.5, 0.0)                  # kitchen/hall open
    b.hw(14.5, 'L', 10.56, T_PART)             # part1/part2
    b.vw(10.56, 14.5, YB, T_CORE)              # stair left
    b.hw(17.02, 8.0, 10.56, T_PART)
    b.vw(8.0, 17.02, YB, T_PART)               # bath
    b.vw(3.2, 14.5, 17.02, T_PART)             # B balcony
    b.hw(17.02, 1.2, 3.2, T_PART)
    b.lab(2.1, 15.8, 'balcony', 1)
    b.door(3.2, 15.8, 0.9, 'room', (0,1))
    b.hw(YB, 'L', 10.56, T_DEM)                # B/C
    b.hw(14.5, 10.56, 15.31, T_CORE)           # stair bottom
    b.hw(18.94, 10.56, 15.31, T_CORE)          # stair top
    b.hw(18.94, 15.68, 17.4, T_DEM)            # strip top facade part
    b.vw(15.25, 14.5, 18.94, 0.12)             # stair right (thin so strip joins S_right)
    b.lab(5.5, 12.8, 'bedroom', 1)
    b.lab(10.0, 12.8, 'kitchen', 1)
    b.lab(5.0, 16.5, 'living', 1)
    b.lab(9.3, 18.2, 'bathroom', 1)
    b.door(CX, 12.8, 1.0, 'entrance', (0,1))
    b.door(8.0, 12.8, 0.85, 'room', (0,1))
    b.door(9.0, 14.5, 0.9, 'room', (1,0))
    b.door(5.5, 14.5, 0.85, 'room', (1,0))
    b.door(9.3, 17.02, 0.8, 'room', (1,0))
    # ===== UNIT C (3.5 -> unit 0) =====
    CRX=13.5; LOGX=5.5
    b.vw(CRX, 18.94, 21.0, T_COR)              # S_right corridor left wall
    b.vw(12.0, 21.0, YS, T_PART)               # kitchen/storage | bed1/bath
    b.hw(21.0, 9.0, 'R', T_PART)               # hall | kitchen/bed1
    b.hw(24.75, 9.0, 'R', T_PART)              # kitchen/bed1 | storage/bath
    b.vw(9.0, YB, YS, T_PART)
    b.hw(24.75, 'L', 9.0, T_PART)              # living | bedroom2
    if logC:
        b.vw(LOGX, 20.73, 24.75, T_PART)
        b.hw(20.73, 1.2, LOGX, T_PART)
        b.lab(2.3, 22.7, 'balcony', 0)
        b.door(LOGX, 22.7, 1.2, 'room', (0,1))
    b.hw(YS, 'L', 'R', T_DEM)                  # C/F
    b.lab(11.0, 20.2, 'corridor', 0)           # C hall
    b.lab(13.8, 22.8, 'bedroom', 0)            # bed1 (right facade)
    b.lab(13.8, 26.3, 'bathroom', 0)
    b.lab(10.5, 22.8, 'kitchen', 0)
    b.lab(10.5, 26.3, 'storeroom', 0)
    b.lab(6.0, 22.5, 'living', 0)
    b.lab(5.5, 26.3, 'bedroom', 0)             # bed2 (left facade)
    b.door(CRX, 20.2, 1.0, 'entrance', (0,1))  # C entrance from S_right
    b.door(12.7, 21.0, 0.9, 'room', (1,0))     # hall -> bed1
    b.door(10.5, 21.0, 0.9, 'room', (1,0))     # hall -> kitchen
    b.door(9.0, 20.2, 0.9, 'room', (0,1))      # hall -> living
    b.door(13.8, 24.75, 0.8, 'room', (1,0))    # bed1 -> bath
    b.door(10.5, 24.75, 0.85, 'room', (1,0))   # kitchen -> storage
    b.door(7.0, 24.75, 0.85, 'room', (1,0))    # living -> bedroom2
    b.door(9.0, 22.8, 0.9, 'room', (0,1))      # living -> kitchen
    # elevator void ring
    b.poly([(12.03,15.74),(14.09,15.74),(14.09,17.73),(12.03,17.73),(12.03,15.74)], 0.45)

def mirror(b):
    # north = south shifted X-1.02, Y -> 56.12-Y ; units 4->5,1->3,0->2
    m = {4:5, 1:3, 0:2}
    nb = Builder()
    for path,t in b.walls:
        nb.walls.append(([(x-1.02, 56.12-y) for x,y in path], t))
    for (x,y),typ,unit in b.labels:
        nb.labels.append(((x-1.02,56.12-y), typ, m[unit] if unit is not None else None))
    for (x,y),w,kind,d in b.doors:
        nb.doors.append(((x-1.02,56.12-y), w, kind, (d[0],-d[1])))
    return nb

if __name__=='__main__':
    import sys
    b = Builder(); build_south(b)
    asg,net,unused = report(b)
