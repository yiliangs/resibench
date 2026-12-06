from data import D
from render import *
c=Canvas(38,44,20);c.grid()
o=Polygon(D['outline']);c.fill(o,(230,230,200))
for cr in D['cores']:
    p=cr['polygon']
    g=Polygon(p['exterior'],p['holes']) if isinstance(p,dict) else Polygon(p)
    c.fill(g,(200,80,80) if cr['type']=='staircase' else (80,80,200))
c.save('o.png')
