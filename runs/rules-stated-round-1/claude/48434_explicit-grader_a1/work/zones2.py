from base import *
F=0.3
inner=OUT.buffer(-F,join_style=2)
cores=unary_union([p for _,p in CORES])
avail=inner.difference(cores)
for name,(v0,v1) in {'A':(8.27,22),'D':(-23,-9.21),'mid':(-7.61,6.67)}.items():
    print(name, avail.intersection(box(0,v0,40,v1)).area)
