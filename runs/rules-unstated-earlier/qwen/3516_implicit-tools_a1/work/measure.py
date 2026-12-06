import json, re
import numpy as np
from shapely.geometry import Polygon
from shapely.ops import unary_union
txt=open('/home/agent/work/prompt.md').read()
data=json.loads(re.search(r'```json\n(.*?)\n```',txt,re.S).group(1))
outline=Polygon(data['outline'])
A=np.array([6.97,0.07]);B=np.array([0.16,14.94]);C=np.array([37.02,35.04]);D=np.array([46.38,15.00])
Lb=np.linalg.norm(D-A);Lt=np.linalg.norm(C-B)
def fwd(s,t):
    return (1-t)*(A+(D-A)*(s/Lb))+t*(B+(C-B)*(s/Lt))
def poly_st(pts): return Polygon([fwd(s,t) for s,t in pts])
coreU=unary_union([Polygon(c['polygon']) for c in data['cores']])
inner=outline.buffer(-0.35,join_style=2)
free=inner.difference(coreU)
def area(pts):
    p=poly_st(pts).intersection(free)
    return p.area
# south band s10.99-42 t0-.56
print('south band', area([(10.99,0),(42,0),(42,0.56),(10.99,0.56)]))
# north band s2-42 t.66-1
print('north band', area([(2,0.66),(42,0.66),(42,1),(2,1)]))
# west wrap
w=area([(0,0),(6.2,0),(6.2,0.56),(0,0.56)])+area([(0,0.66),(13.2,0.66),(13.2,1),(0,1)])+area([(0,0.56),(2,0.56),(2,0.66),(0,0.66)])
print('west wrap', w)
# corridor spine approx
print('spine', area([(2,0.56),(41.55,0.56),(41.55,0.66),(2,0.66)]))
print('landing', area([(6.2,0.30),(8.28,0.30),(8.28,0.56),(6.2,0.56)]))
print('total free', free.area)
# north-east leftover if unit3 s13.2-27
print('NE leftover s27.2-42 north', area([(27.2,0.66),(42,0.66),(42,1),(27.2,1)]))
print('south-east s29.8-42', area([(29.8,0),(42,0),(42,0.56),(29.8,0.56)]))
