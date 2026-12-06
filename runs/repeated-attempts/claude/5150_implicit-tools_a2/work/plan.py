# demising/core
H(6.12,10.5,23.7,D)
V(16.95,-2.4,6.12,D)
H(-2.4,16.95,23.49,D)
add([(23.49,-9.5),(23.485,-0.54),(23.465,3.82),(23.46,4.6)],0.26)
V(20.3,-9.5,-2.4,D)
# unit1
V(16.95,6.12,16.8)
H(11.4,16.95,25.8)
V(20.6,11.4,16.8)
H(10.2,18.9,21.9)
V(21.9,6.12,11.4)
V(18.9,6.12,10.2)
H(7.9,18.9,21.9)
H(9.0,10.5,16.95,0)
V(15.0,12.2,16.8,0.2); H(12.2,10.5,15.0,0.2)
V(23.0,13.0,16.8,0.2); H(13.0,23.0,25.8,0.2)
# unit2
V(14.9,-1.2,6.12)
H(2.4,10.5,14.9)
H(-1.2,10.5,16.95)
H(3.5,14.9,16.95)
V(16.0,-9.5,-1.2,0)
# unit0
H(-0.4,23.49,36.5)
V(27.4,-0.4,4.6); V(31.3,-0.4,4.6)
H(-1.6,23.49,32.4); H(-1.6,33.6,36.5)
H(-3.5,28.2,36.5)
V(28.2,-3.5,-1.6); V(28.2,-9.5,-3.5,0)
V(30.8,-3.5,-1.6); V(32.4,-3.5,-1.6); V(33.6,-3.5,-1.6)
V(31.6,-9.5,-3.5)
V(33.7,-9.5,-5.2,0.2); H(-5.2,33.7,36.5,0.2)
labels=[
 dict(at=(17.8,2.0),type='corridor'),
 dict(at=(13.0,10.5),type='living',unit=1),
 dict(at=(13.0,7.5),type='kitchen',unit=1),
 dict(at=(12.8,14.5),type='balcony',unit=1),
 dict(at=(24.0,14.5),type='balcony',unit=1),
 dict(at=(34.6,-6.5),type='balcony',unit=0),
 dict(at=(17.9,8.5),type='corridor',unit=1),
 dict(at=(20.4,9.0),type='bathroom',unit=1),
 dict(at=(20.4,7.0),type='bathroom',unit=1),
 dict(at=(18.8,13.5),type='bedroom',unit=1),
 dict(at=(22.8,13.5),type='bedroom',unit=1),
 dict(at=(23.4,8.5),type='bedroom',unit=1),
 dict(at=(13.2,4.2),type='bedroom',unit=2),
 dict(at=(13.2,0.6),type='bedroom',unit=2),
 dict(at=(15.9,1.0),type='corridor',unit=2),
 dict(at=(15.9,4.7),type='bathroom',unit=2),
 dict(at=(13.5,-4.5),type='living',unit=2),
 dict(at=(18.0,-5.0),type='kitchen',unit=2),
 dict(at=(21.8,-5.0),type='balcony',unit=0),
 dict(at=(25.4,1.8),type='bedroom',unit=0),
 dict(at=(29.3,1.8),type='bedroom',unit=0),
 dict(at=(33.4,1.8),type='bedroom',unit=0),
 dict(at=(26.0,-1.0),type='corridor',unit=0),
 dict(at=(26.0,-5.0),type='living',unit=0),
 dict(at=(29.9,-5.5),type='kitchen',unit=0),
 dict(at=(32.6,-5.0),type='bedroom',unit=0),
 dict(at=(29.5,-2.8),type='bathroom',unit=0),
 dict(at=(31.6,-2.5),type='bathroom',unit=0),
 dict(at=(34.6,-2.5),type='storeroom',unit=0),
]
doors=[
 ((17.8,6.12),1.0,'entrance'),((16.95,0.3),1.0,'entrance'),((23.48,-1.04),0.9,'entrance'),
 ((16.95,9.6),0.9,'room'),((16.95,7.4),0.8,'room'),((18.9,7.1),0.8,'room'),((18.9,9.0),0.8,'room'),
 ((19.6,11.4),0.8,'room'),((21.3,11.4),0.8,'room'),((21.9,10.8),0.8,'room'),((15.0,13.6),0.9,'room'),((23.0,14.0),0.8,'room'),((33.7,-6.3),0.8,'room'),
 ((14.9,2.95),0.8,'room'),((14.9,1.6),0.8,'room'),((15.9,3.5),0.8,'room'),((15.45,-1.2),0.9,'room'),
 ((25.8,-1.6),0.9,'room'),((25.5,-0.4),0.8,'room'),((29.3,-0.4),0.8,'room'),((32.3,-0.4),0.8,'room'),
 ((29.5,-1.6),0.8,'room'),((31.6,-1.6),0.8,'room'),((33.6,-2.5),0.8,'room'),((33.0,-3.5),0.8,'room'),
 ((23.49,-5.0),0.9,'room'),
]
