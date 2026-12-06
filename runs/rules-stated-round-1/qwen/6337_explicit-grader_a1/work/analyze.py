import json, math
import numpy as np
from shapely.geometry import Polygon

data = json.loads(open('input.json').read())
outline = data['outline']
P = Polygon(outline)
print('area', P.area, 'bounds', P.bounds)

# edge directions weighted by length
from collections import defaultdict
dirs = []
n = len(outline)
tot = 0
for i in range(n):
    a = np.array(outline[i]); b = np.array(outline[(i+1)%n])
    d = b-a; L = np.linalg.norm(d)
    if L < 0.3: continue
    ang = math.degrees(math.atan2(d[1], d[0])) % 90
    dirs.append((ang, L))
    tot += L
# cluster mod 90 within 5 deg
dirs.sort()
clusters = []
for ang, L in dirs:
    placed = False
    for c in clusters:
        if min(abs(ang-c['ang']), 90-abs(ang-c['ang'])) < 5:
            c['L'] += L; c['angs'].append((ang,L)); placed=True; break
    if not placed:
        clusters.append({'ang': ang, 'L': L, 'angs': [(ang,L)]})
for c in sorted(clusters, key=lambda c:-c['L']):
    w = sum(a*l for a,l in c['angs'])/c['L']
    print('cluster ang %.2f len %.2f (%.1f%%)' % (w, c['L'], 100*c['L']/tot))
print('perimeter', P.length)
