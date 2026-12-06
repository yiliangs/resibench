from build import *
import build as B

HALL = 1.2

def make_unit(F, a0, facade_rooms, last_rooms, unit, D, DF, open_kitchen=True, side_walls=(True,True), outer=True, entrance=True):
    a1 = a0 + sum(w for w,_ in facade_rooms)
    wall([F(a0,-1.6),F(a0,D)],0.15)
    wall([F(a1,-1.6),F(a1,D)],0.15)
    wall([F(a0,D),F(a1,D)],0.15)
    if not last_rooms:
        a=a0
        for i,(w,typ) in enumerate(facade_rooms):
            if i>0: wall([F(a,0),F(a,D)],0.0)
            seed(F(a+w/2, D/2), typ, unit)
            a+=w
        if entrance: door(F(a0+sum(w for w,_ in facade_rooms)/2, D), 1.0, 'entrance')
        return a1
    wall([F(a0,DF),F(a1,DF)],0.10)
    wall([F(a0,DF+HALL),F(a1,DF+HALL)],0.10)
    seed(F(a0+0.6, DF+HALL/2), 'corridor', unit)
    a=a0; prev=None
    for i,(w,typ) in enumerate(facade_rooms):
        if i>0:
            t = 0.0 if (open_kitchen and {prev,typ}=={'kitchen','living'}) else 0.10
            wall([F(a,0),F(a,DF)],t)
        seed(F(a+w/2, DF/2), typ, unit)
        if typ!='kitchen' or not open_kitchen: door(F(a+w/2, DF), 0.9, 'room')
        a+=w; prev=typ
    a=a0
    for i,(w,typ) in enumerate(last_rooms):
        if i>0: wall([F(a,DF+HALL),F(a,D)],0.10)
        seed(F(a+w/2, DF+HALL+(D-DF-HALL)/2), typ, unit)
        if typ=='corridor':
            door(F(a+w/2, D), 1.0, 'entrance'); door(F(a+w/2, DF+HALL), 0.9, 'room')
        else: door(F(a+w/2, DF+HALL), 0.9, 'room')
        a+=w
    return a1

def core_wall(poly, t=0.15): wall(list(poly.exterior.coords), t)

# unit 1 (4.5,106) NW u-3..14.8, north facade, D6.3 DF3.4
make_unit(lambda a,b: rw(a,b), 0.0,
  [(4.2,'bedroom'),(3.2,'bedroom'),(3.2,'bedroom'),(4.6,'living'),(2.6,'kitchen')],
  [(4.2,'bathroom'),(3.2,'bathroom'),(2.8,'storeroom'),(1.2,'corridor'),(2.8,'storeroom'),(3.6,'bathroom')],
  1, 7.6, 3.4)
# unit 3 (4.5,104) SW u2..17, south facade, D7.6 DF4.0
make_unit(lambda a,b: rw(a,15.2-b), 0.0,
  [(3.6,'bedroom'),(2.7,'bedroom'),(2.7,'bedroom'),(4.0,'living'),(2.0,'kitchen')],
  [(3.6,'bathroom'),(2.7,'bathroom'),(2.4,'storeroom'),(1.2,'corridor'),(2.4,'storeroom'),(2.7,'bathroom')],
  3, 6.3, 4.0)
# unit 5 (4.5,99) bend-south u-13..2, south facade, D7.6 DF4.0
make_unit(lambda a,b: rw(a,15.2-b), -13.0,
  [(3.1,'bedroom'),(2.3,'bedroom'),(2.3,'bedroom'),(3.5,'living'),(1.8,'kitchen')],
  [(3.1,'bathroom'),(2.3,'bathroom'),(2.0,'storeroom'),(1.2,'corridor'),(2.0,'storeroom'),(2.4,'bathroom')],
  5, 8.9, 4.6)
# unit 0 (3.5,82) west s3..13.5, west facade t14.2, D7.6 DF4.7
make_unit(lambda a,b: lw(a,14.2-b), 3.0,
  [(3.0,'bedroom'),(2.4,'bedroom'),(3.3,'living'),(1.9,'kitchen')],
  [(3.0,'bathroom'),(2.5,'storeroom'),(1.2,'corridor'),(2.0,'storeroom'),(1.8,'bathroom')],
  0, 8.6, 4.7, open_kitchen=False)
# unit 2 (3.5,82) cap s0..5 full width (facade top), single row DF=5? use two-row D5 DF3 hall1.2 last0.8 -> baths facade instead: single row
make_unit(lambda a,b: lw(b,a), 0.0,
  [(4.7,'bedroom'),(3.4,'bedroom'),(4.0,'living'),(1.9,'kitchen')],
  [], 2, 5.0, 5.0, side_walls=(True,True), outer=False, entrance=False)
# unit 2 east part s5..10.6 t0..5 : facade east t0, single row
make_unit(lambda a,b: lw(a,b), 5.0,
  [(3.0,'bedroom'),(2.6,'bathroom')],
  [], 2, 4.4, 4.4, side_walls=(False,True), outer=True, entrance=False)

# unit 4 (4.5,100) east u24..32 full depth
def u4():
    a0,a1=24.0,32.0
    wall([rw(a0,-1.6),rw(a0,16.6)],0.15)
    wall([rw(a1,-1.6),rw(a1,16.6)],0.15)
    for w in (4.0,5.2,8.2,9.4):
        wall([rw(a0,w),rw(a1,w)],0.10)
    a=a0
    for i,(w,typ) in enumerate([(3.2,'bedroom'),(2.9,'bedroom'),(1.9,'kitchen')]):
        if i>0: wall([rw(a,0),rw(a,4.0)],0.10)
        seed(rw(a+w/2,2.0),typ,4); door(rw(a+w/2,4.0),0.9,'room'); a+=w
    seed(rw(a0+0.6,4.6),'corridor',4)
    a=a0
    for i,(w,typ) in enumerate([(2.0,'bathroom'),(1.8,'bathroom'),(1.6,'storeroom'),(1.4,'corridor'),(1.2,'storeroom')]):
        if i>0: wall([rw(a,5.2),rw(a,8.2)],0.10)
        seed(rw(a+w/2,6.7),typ,4)
        door(rw(a+w/2,5.2),0.9,'room')
        if typ=='corridor': door(rw(a+w/2,8.2),0.9,'room')
        a+=w
    seed(rw(a0+0.6,8.8),'corridor',4)
    a=a0
    for i,(w,typ) in enumerate([(4.6,'living'),(3.4,'bedroom')]):
        if i>0: wall([rw(a,9.4),rw(a,15.2)],0.10)
        seed(rw(a+w/2,12.3),typ,4); door(rw(a+w/2,9.4),0.9,'room'); a+=w
    door(rw(24.0,4.6),1.0,'entrance')
u4()
# balcony tip-east u32..40
wall([rw(32.0,-1.6),rw(32.0,16.6)],0.15)
seed(rw(36,7),'balcony',4)
door(rw(32.0,12.3),1.2,'room')


# fill public circulation pockets
for q in [(34.4,7.6),(13.4,18.5),(25.3,7.6),(12.7,10.1),(9.4,17.8),(19.3,6.9),(18.7,12.6),(8.4,16.8),(5.4,19.0),(11.2,17.2),(12.9,15.0),(9.3,21.6)]:
    seed(q,'corridor')
seed((51.8,9.0),'balcony',4)
seed((45.8,2.3),'bedroom',4)
for c in CORES: core_wall(c,0.15)

if __name__=='__main__':
    faces=compute_faces(); fa=assign(faces); render(fa)
    tot={}
    for f,lab in fa:
        if lab and lab[1] is not None: tot[lab[1]]=tot.get(lab[1],0)+f.area
    print('unlabelled', round(sum(f.area for f,l in fa if l is None),1))
    for u in sorted(tot): print('unit',u,round(tot[u],1))
