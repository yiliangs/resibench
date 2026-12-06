import json, math
import numpy as np
from shapely.geometry import Polygon, LineString, box
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/input.json'))
top = np.array([38.77,13.65]) - np.array([3.64,22.75])
bot = np.array([35.29,0.02]) - np.array([3.64,8.33])
dvec = (top/np.linalg.norm(top) + bot/np.linalg.norm(bot)); dvec /= np.linalg.norm(dvec)
nvec = np.array([-dvec[1], dvec[0]]); o = np.array([3.64, 8.33])
def to_uv(p):
    q = np.array(p) - o; return (float(q@dvec), float(q@nvec))
def to_xy(p):
    q = o + p[0]*dvec + p[1]*nvec; return [round(float(q[0]),2), round(float(q[1]),2)]
inner = Polygon([to_uv(p) for p in data['outline']]).buffer(-0.3, join_style=2)
cores = unary_union([Polygon([to_uv(p) for p in c['polygon']]) for c in data['cores']])

W=[]
def wall(pts,t): W.append((pts,t))
# corridor (jog)
wall([(3.66,4.50),(12.16,4.50)],0.12)
wall([(16.91,4.50),(25.39,4.50)],0.12)
wall([(3.66,5.88),(10.86,5.88)],0.12)
wall([(10.86,7.96),(18.21,7.96)],0.12)
wall([(12.16,6.54),(16.91,6.54)],0.12)
wall([(18.21,5.89),(25.39,5.89)],0.12)
wall([(12.16,4.50),(12.16,6.54)],0.20)
wall([(16.91,4.50),(16.91,6.54)],0.20)
wall([(3.66,4.50),(3.66,5.88)],0.20)
wall([(25.39,4.50),(25.39,5.89)],0.20)
# stair1 core
wall([(3.56,7.22),(9.20,7.22)],0.20)
wall([(9.20,7.22),(9.20,5.88)],0.20)
wall([(10.86,5.88),(10.86,9.53)],0.20)
wall([(3.56,9.53),(10.86,9.53)],0.20)
wall([(3.56,7.22),(3.56,9.53)],0.20)
# stair2 core
wall([(20.01,7.23),(25.49,7.23)],0.20)
wall([(20.01,5.89),(20.01,7.23)],0.20)
wall([(18.21,5.89),(18.21,9.54)],0.20)
wall([(18.21,9.54),(25.49,9.54)],0.20)
wall([(25.49,7.23),(25.49,9.54)],0.20)
# shaft
wall([(21.85,4.12),(21.85,4.50)],0.20)
wall([(23.70,4.12),(23.70,4.50)],0.20)
wall([(21.85,4.12),(23.70,4.12)],0.20)
# demising  w=5.8 e=6.2 g=7.8 a=7.06 c=23.0 dd=21.85
wall([(-3.9,5.80),(3.66,5.80)],0.20)
wall([(7.80,4.50),(7.80,-0.2)],0.20)
wall([(7.06,9.53),(7.06,14.2)],0.20)
wall([(21.85,4.50),(21.85,-0.2)],0.20)
wall([(25.39,5.89),(25.39,6.20)],0.20)          # strip2(EU) | EL
wall([(25.39,6.20),(33.2,6.20)],0.20)          # east split e=6.2
wall([(23.00,9.54),(23.00,14.2)],0.20)         # MU/EU above st2 c=23.0

def wp(pts,t):
    return LineString(pts).buffer(max(t,0.002)/2, cap_style=2, join_style=2)
walls_u = unary_union([wp(p,t) for p,t in W])
free = inner.difference(cores).difference(walls_u)
comps = [c for c in (free.geoms if free.geom_type=='MultiPolygon' else [free]) if c.area>0.05]
comps.sort(key=lambda c:-c.area)
print('n',len(comps),'free',round(sum(c.area for c in comps),2))
for i,c in enumerate(comps):
    p=c.representative_point()
    print(i,'A %.2f'%c.area,'uv(%.2f,%.2f)'%(p.x,p.y),'bnd',tuple(round(v,2) for v in c.bounds))
json.dump(W,open('/home/agent/work/walls2.json','w'))
