import json, math
import numpy as np
from rot import rot, irot, data, out, cores, THETA

verts = [rot(p) for p in data['outline']]
n = len(verts)
print('rotated outline vertices (u,v) and edge lengths:')
for i in range(n):
    u,v = verts[i]
    u2,v2 = verts[(i+1)%n]
    L = math.hypot(u2-u, v2-v)
    print(f'{i:3d} ({u:7.3f},{v:7.3f})  edge {L:6.3f}  ang {math.degrees(math.atan2(v2-v,u2-u))%180:7.2f}')
