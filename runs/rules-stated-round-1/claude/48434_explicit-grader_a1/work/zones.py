from base import *
F=0.3
inner=OUT.buffer(-F,join_style=2)
cores=unary_union([p for _,p in CORES])
avail=inner.difference(cores)
print('outline',OUT.area,'inner',inner.area,'avail',avail.area)
for name,(v0,v1) in {'A':(12.21,22),'D':(-23,-13.1),'Dalt':(-23,-11.73),'mid':(-9.11,8.07),'mid2':(-7.8,8.07)}.items():
    print(name, avail.intersection(box(0,v0,40,v1)).area)
