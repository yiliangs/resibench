from base import *
from shapely.geometry import box
F=0.4
inner=OUT.buffer(-F, join_style=2)
cores=unary_union(CORES)
def a(*bs):
    g=unary_union([inner.intersection(b) for b in bs]).difference(cores); return round(g.area,2)
print('Anorth',a(box(0,7.14,5.71,18)),'Asouth',a(box(0,0,5.71,6.94)))
print('C',a(box(5.91,0,10.1,7.31)),'B',a(box(5.91,11.7,10.1,18)))
for x in [12,12.5,13,13.5,14]:
    print('Ewest to',x,a(box(10.3,0,x,8.2)),'Eeast',a(box(x+0.1,0,19.86,8.2)))
print('D',a(box(10.3,10.2,19.86,18)),'F',a(box(20.06,11.67,24.17,18)),'Hn',a(box(24.37,7.14,30.5,18)))
print('G',a(box(20.06,0,24.58,5.9)),'G7',a(box(20.06,0,24.58,7.26)),'Hs',a(box(24.78,0,30.5,6.94)))
print('NWbal',a(box(0,14.81,2.16,18)),'NEbal',a(box(27.94,14.81,30.5,18)))
print('---')
print('Atop',a(box(0,11.7,5.71,18)),'Alow',a(box(0,0,5.71,11.5)))
print('Hntop',a(box(24.37,11.67,30.5,18)),'Hnmid',a(box(24.37,7.14,30.5,11.47)))
print('north total', a(box(0,11.7,5.71,18),box(5.91,11.7,10.1,18),box(10.3,10.2,19.86,18),box(20.06,11.67,24.17,18),box(24.37,11.67,30.5,18)))
print('south total', a(box(0,0,5.71,11.5),box(5.91,0,10.1,7.31),box(10.3,0,19.86,8.2),box(20.06,0,24.58,5.9),box(24.78,0,30.5,6.94),box(24.37,7.14,30.5,11.47)))
