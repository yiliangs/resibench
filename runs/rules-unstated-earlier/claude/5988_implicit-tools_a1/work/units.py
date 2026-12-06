# executed inside gen.py namespace
def wl(pts,t=IT): wall([L(*p) if isinstance(p,tuple) and len(p)==2 and not isinstance(p[0],list) else p for p in pts],t)
def LL(*a): return L(*a)
x4,x0,Y=P['x4'],P['x0'],P['Y']
lab(L(21,1),'corridor')
# J demising between unit1 (L) and unit0 (R)
wall([jL(-8.84),jL(cSL)],DT)
# ---------------- unit 4 (L) ----------------
lv=P.get('u4lv',-1.0)
wall([L(x4,cSL),L(x4,10.44)],IT)
wall([L(10.2,lv),L(x4,lv)],0)
wall([L(x4,-6.3),L(10.2,-6.3)],IT)   # loggia
wall([L(10.2,2.6),L(x4,2.6)],IT); wall([L(16.55,2.0),L(18.3,2.0)],IT)
wall([L(10.2,5.6),L(x4,5.6)],IT)
wall([L(12.3,10.44),L(16.55,10.44)],IT)
wall([L(16.55,2.0),L(16.55,15.2)],IT)
wall([L(16.55,4.6),L(19.0,4.6)],IT)
wall([L(16.55,7.0),L(19.0,7.0)],IT)
wall([L(16.55,8.5),L(20.575,8.5)],IT)
lab(L(12.5,-4),'living',4); lab(L(12.5,0.5),'kitchen',4); lab(L(12.0,-7.5),'balcony',4)
lab(L(12.5,4.1),'bedroom',4); lab(L(12.5,7.2),'bedroom',4); lab(L(14.6,12.5),'bedroom',4); lab(L(18.5,12.0),'bedroom',4)
lab(L(17.7,3.3),'bathroom',4); lab(L(17.7,5.8),'bathroom',4); lab(L(17.7,7.75),'storeroom',4); lab(L(16.6,0.9),'corridor',4)
door(L(18.3,0.9),1.0,'entrance'); door(L(x4,0.9),0.9); door(L(12.3,-6.3),0.9)
door(L(x4,4.1)); door(L(x4,7.2)); door(L(15.75,10.44)); door(L(16.55,9.5))
door(L(16.55,3.3),0.8); door(L(16.55,5.8),0.8); door(L(16.55,7.75),0.8)
# ---------------- unit 1 (L) SE-left ----------------
ca=cSL-0.125
wall([L(18.53,-9.2),L(18.53,-4.07)],IT)
wall([L(21.73,-9.2),L(21.73,cSL)],IT)
wall([L(x4,-4.07),L(21.73,-4.07)],IT)
wall([L(x4,-2.7),L(19.63,-2.7)],IT)
wall([L(17.95,-2.7),L(17.95,cSL)],IT)
wall([L(19.63,-2.7),L(19.63,cSL)],IT)
lg=P.get('u1lg',26.0)
wall([L(lg,-9.2),L(lg,-5.0),jL(-5.0)],IT)   # loggia
wall([L(21.73,-2.0),jL(-2.0)],0)            # living | kitchen strip (open)
wall([L(24.97,-2.0),L(24.97,cSL)],IT)        # wc/store | kitchen
wall([L(23.33,-2.0),L(23.33,cSL)],IT)        # wc | store
wall([L(21.73,-2.0),L(24.97,-2.0)],IT)
lab(L(16.8,-6.3),'bedroom',1); lab(L(20.1,-6.3),'bedroom',1); lab(L(24,-5.5),'living',1); lab(L(28,-1.2),'kitchen',1)
lab(L(28.2,-7),'balcony',1); lab(L(16.5,-1.5),'bathroom',1); lab(L(18.8,-1.5),'storeroom',1); lab(L(20.6,-2.0),'corridor',1)
lab(L(22.5,-1.2),'bathroom',1); lab(L(24.1,-1.2),'storeroom',1)
door(L(20.6,cSL),1.0,'entrance'); door(L(16.8,-4.07)); door(L(20.1,-4.07)); door(L(21.73,-3.4),0.9)
door(L(16.5,-2.7),0.8); door(L(18.8,-2.7),0.8); door(L(21.73,-1.2),0.8); door(L(24.1,-2.0),0.8); door(L(lg+1.5,-5.0),0.9)
# ---------------- unit 3 (NW-mid) ----------------
b=cNL+0.125
wall([L(23.695,7.57),jL(7.57)],IT)
wall([L(23.695,6.17),L(26.23,6.17)],IT); wall([L(26.23,cNL),L(26.23,6.17)],IT)
wall([L(27.73,cNL),L(27.73,6.17)],IT)
wall([L(26.23,6.17),L(27.73,6.17)],IT)
wall([L(26.93,7.57),L(26.93,12.9)],IT)
wall([jL(cNL),jL(13.0)],IT)
wall([jR(3.57),R(35.0,3.57)],0)
wall([R(35.0,cNR),R(35.0,3.57),R(36.795,3.57)],IT)
wall([R(33.9,8.8),R(33.9,5.3),R(36.795,5.3)],IT)  # loggia
lab(L(25.3,10),'bedroom',3); lab(L(28.4,10),'bedroom',3); lab(L(25.,4.2),'bathroom',3); lab(L(27.0,4.2),'bathroom',3)
lab(L(28.8,4.5),'corridor',3); lab(R(32.5,5.5),'living',3); lab(R(32.5,1.5),'kitchen',3); lab(R(35.9,1.5),'storeroom',3); lab(R(35.5,7),'balcony',3)
door(L(28.8,cNL),1.0,'entrance'); door(L(25.3,7.57)); door(L(28.4,7.57)); door(L(25.3,6.17),0.8); door(L(26.23,5.2),0.7)
door(R(35.0,2.0),0.8); door(jL(6.87),0.9); door(R(35.3,5.3),0.9)
# ---------------- unit 0 (R) ----------------
s=cSR-0.125
wall([R(x0,-13.6),R(x0,cSR)],DT)
wall([jR(-7.47),R(32.63,-7.47)],0)
wall([R(32.63,cSR),R(32.63,-7.47),R(34.43,-7.47)],IT)
wall([R(34.43,-13.6),R(34.43,cSR)],IT)
wall([R(34.43,-8.57),R(x0,-8.57)],IT)
wall([R(34.43,-5.5),R(x0,-5.5)],IT)
lab(R(32.5,-9.5),'living',0); lab(R(31.3,-5),'kitchen',0); lab(R(33.5,-5),'corridor',0)
lab(R(36.2,-11),'bedroom',0); lab(R(36.2,-7),'bathroom',0); lab(R(36.2,-4.3),'storeroom',0)
door(R(33.5,cSR),1.0,'entrance'); door(R(34.43,-7.0),0.8); door(R(34.43,-4.3),0.8); door(R(33.5,-7.47),0.9)
door(R(34.43,-9.3),0.9);
# ---------------- unit 2 (R) ----------------
wall([R(41.545,Y),R(51.5,Y)],DT)
wall([R(x0,-9.17),R(41.545,-9.17)],IT)
wall([R(39.87,-9.17),R(39.87,cSR)],IT)
wall([R(x0,-7.23),R(39.87,-7.23)],IT)
wall([R(41.545,-13.6),R(41.545,Y)],IT)
lab(R(39.6,-11),'bedroom',2); lab(R(43,-10.5),'kitchen',2); lab(R(47.5,-10.5),'living',2); lab(R(40.7,-6),'corridor',2)
lab(R(38.9,-5),'bathroom',2); lab(R(38.9,-8.2),'storeroom',2)
wall([R(44.4,-13.6),R(44.4,Y)],0)
wall([R(P.get('lg2',48.3),-13.6),R(P.get('lg2',48.3),-10.0),R(51.2,-10.0)],IT)
lab(R(49.5,-11.8),'balcony',2); door(R(49.3,-10.0),0.9)
door(R(40.7,cSR),1.0,'entrance'); door(R(40.7,-9.17),0.85); door(R(41.545,-8.62),0.85); door(R(39.87,-5.0),0.8); door(R(39.87,-8.2),0.8)
# ---------------- unit 5 (R) ----------------
wall([R(41.545,cSR),R(51,cSR)],IT)
wall([R(44.4,Y),R(44.4,cSR)],0)
wall([R(41.545,-1.17),R(44.67,-1.17),R(44.67,4.57),R(41.545,4.57),R(41.545,2.945)],IT)
wall([R(41.545,1.93),R(44.67,1.93)],IT)
wall([R(46.17,cSR),R(46.17,6.0)],IT)
wall([R(46.17,0.83),R(50.5,0.83)],IT)
wall([R(39.975,6.0),R(48.0,6.0)],IT)
wall([R(43.9,6.0),R(43.9,11.2)],IT)
lab(R(46.5,-5.5),'living',5); lab(R(42.8,-5.5),'kitchen',5); lab(R(42.4,-2),'corridor',5);
lab(R(43.1,0.4),'bathroom',5); lab(R(43.1,3.2),'bathroom',5); lab(R(48,-1),'bedroom',5); lab(R(48,2.8),'bedroom',5)
lab(R(42,8.5),'bedroom',5); lab(R(45.8,8.5),'bedroom',5)
door(R(41.545,-2.0),1.0,'entrance'); door(R(45.4,cSR),0.9); door(R(44.67,0.4),0.8); door(R(44.67,3.2),0.8)
door(R(46.17,-1.0),0.85); door(R(46.17,2.8),0.85);
door(R(42.0,6.0),0.85); door(R(45.35,6.0),0.85)
