import numpy as np
from geom import DATA, OUTLINE, CORES, rotate_frame

TH = 39.049407189133916
to_local, to_world = rotate_frame(TH)
L = to_local(OUTLINE.exterior.coords)
print('outline local (u,v):')
for (x, y), (u, v) in zip(DATA['outline'], L):
    print(f'  world {x:6.2f},{y:6.2f}   local {u:7.2f},{v:7.2f}')
print('local bounds u', L[:, 0].min(), L[:, 0].max(), 'v', L[:, 1].min(), L[:, 1].max())
for t, g in CORES:
    print(t)
    for (x, y), (u, v) in zip(g.exterior.coords, to_local(g.exterior.coords)):
        print(f'  world {x:6.2f},{y:6.2f}   local {u:7.2f},{v:7.2f}')
