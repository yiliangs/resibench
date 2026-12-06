import json, math
import numpy as np
from shapely.geometry import Polygon
from shapely.affinity import rotate, translate

inp = json.load(open('input.json'))
TH = 118.45  # long-edge angle; rotate by -TH so long axis -> +x

def rot(p):
    a = math.radians(-TH)
    c, s = math.cos(a), math.sin(a)
    return [round(c*p[0]-s*p[1],3), round(s*p[0]+c*p[1],3)]

outline = Polygon([rot(p) for p in inp['outline']])
print('rotated outline bounds', outline.bounds)
print('rotated outline pts:')
print([rot(p) for p in inp['outline']])
cores = []
for c in inp['cores']:
    poly = Polygon([rot(p) for p in c['polygon']])
    cores.append((c['type'], poly))
    print(c['type'], 'bounds', [round(v,2) for v in poly.bounds], 'area', round(poly.area,2), 'valid', poly.is_valid)
tot = sum(p.area for t,p in cores)
print('total core area', round(tot,2))
print('plate', outline.area, 'net programme', sum(u['net_area'] for u in inp['programme']))

# save rotated geometry
json.dump({'outline':[rot(p) for p in inp['outline']],
           'cores':[{'type':c['type'],'polygon':[rot(p) for p in c['polygon']]} for c in inp['cores']],
           'theta':TH}, open('rotated.json','w'))

try:
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(16,10))
    x,y = outline.exterior.xy; ax.plot(x,y,'k-')
    for t,p in cores:
        x,y = p.exterior.xy
        ax.fill(x,y, 'red' if t=='staircase' else ('blue' if t=='elevator' else 'gray'), alpha=0.6)
    ax.set_aspect('equal'); ax.grid(True, which='both', alpha=0.3)
    ax.set_xticks(np.arange(-5,45,1)); ax.set_yticks(np.arange(-5,25,1))
    plt.savefig('rotated.png', dpi=110, bbox_inches='tight')
    print('plot saved')
except ImportError as e:
    print('no matplotlib', e)
