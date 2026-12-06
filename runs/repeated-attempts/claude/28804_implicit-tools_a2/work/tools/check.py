import sys,json; sys.path.insert(0,'/home/agent/work/tools')
from geo import *
L=json.load(open('/home/agent/work/layout.json'))
parts,res=build(L)
tot={}
used=set()
for lab,p in res:
    a=p.area if p else None
    print(lab['type'],lab.get('unit'),round(a,2) if a else 'NONE', 'min-dim~', p and round(min(p.minimum_rotated_rectangle.exterior.length/2 - 0,999),2))
    if p: 
        if id(p) in used: print('  DUP LABEL')
        used.add(id(p)); tot[lab.get('unit')]=tot.get(lab.get('unit'),0)+a
print(tot)
for p in parts:
    if id(p) not in used: print('unlabelled',round(p.area,3), p.representative_point())
