import json, math
import numpy as np
from shapely.geometry import Polygon, Point
from shapely.affinity import rotate

d = json.load(open('/home/agent/work/input.json'))
TH = math.radians(21.0)
C, S = math.cos(TH), math.sin(TH)

def to_uv(p):
    x, y = p
    return (x*C + y*S, -x*S + y*C)

def to_xy(p):
    u, v = p
    return (u*C - v*S, u*S + v*C)

outline = Polygon([to_uv(p) for p in d['outline']])
cores = [Polygon([to_uv(p) for p in c['polygon']]) for c in d['cores']]
print('outline uv bounds', [round(t,2) for t in outline.bounds], 'area', round(outline.area,2))
for c, p in zip(d['cores'], cores):
    print(c['type'], [round(t,2) for t in p.bounds])
print('outline uv vertices:')
print([[round(a,2),round(b,2)] for a,b in outline.exterior.coords])

minx,miny,maxx,maxy = outline.bounds
W,H = 110, 80
grid=[[' ']*W for _ in range(H)]
for r in range(H):
    for c in range(W):
        u=minx+(c+0.5)*(maxx-minx)/W
        v=maxy-(r+0.5)*(maxy-miny)/H
        p=Point(u,v)
        ch=' '
        if outline.contains(p):
            ch='.'
            for i,cp in enumerate(cores):
                if cp.contains(p):
                    ch={'staircase':'S','elevator':'E','shaft':'#'}[d['cores'][i]['type']]
        grid[r][c]=ch
# column ruler
print('    ' + ''.join(str(int(minx+c*(maxx-minx)/W)%10) if c%5==0 else ' ' for c in range(W)))
for r in range(H):
    v=maxy-(r+0.5)*(maxy-miny)/H
    print(f'{v:5.1f}'+''.join(grid[r]))
