import json
from shapely.geometry import Polygon, LineString, Point
from shapely.ops import unary_union
from design import toL
exec(open('check.py').read().split('# doors')[0].replace('print(','(lambda *a,**k:None)('))
sym={}
chars='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789'
for n,j in enumerate(lab): sym[j]=chars[n]
import math
from design import toG
dset=[LineString([(0,0),(0,0.001)])]
for y in range(66,-36,-1):
    row=''
    for x in range(44,146):
        X,Y=x/4,y/4
        p=Point(toG((X,Y)))
        ch=' '
        if not OL.contains(p): ch=' '
        elif not inner.contains(p): ch='#'
        elif any(c.contains(p) for c in cores): ch='%'
        elif WU.contains(p): ch='+'
        else:
            for j,fc in enumerate(faces):
                if fc.contains(p): ch=sym.get(j,'?')
        row+=ch
    print(row)
for j in lab: print(sym[j],lab[j]['type'],lab[j].get('unit','pub'),round(faces[j].area,1))
