import json, math
from shapely.geometry import Polygon, Point, LineString
from shapely.ops import unary_union

data = json.load(open('/home/agent/work/prompt.md').read() and open('/dev/stdin')) if False else None

inp = {"floor_id": 9270, "units": 4, "outline": [[6.53, 5.16], [6.49, 5.21], [6.61, 5.3], [3.94, 9.24], [3.84, 9.17], [3.79, 9.23], [3.7, 9.35], [3.81, 9.43], [2.81, 10.91], [1.85, 12.33], [1.76, 12.27], [1.63, 12.45], [1.74, 12.53], [1.35, 13.11], [0.85, 13.84], [0.12, 13.32], [0.0, 13.5], [1.85, 14.84], [5.11, 17.22], [5.41, 17.43], [5.83, 17.73], [5.93, 17.81], [7.86, 19.21], [11.04, 21.52], [11.05, 21.53], [11.06, 21.54], [14.1, 23.75], [16.9, 25.79], [16.97, 25.69], [17.02, 25.63], [17.06, 25.57], [16.71, 25.31], [16.5, 25.16], [17.99, 22.96], [18.85, 21.68], [19.27, 21.99], [19.7, 22.31], [19.76, 22.23], [20.34, 21.43], [20.4, 21.35], [20.02, 21.08], [19.46, 20.67], [21.51, 17.65], [21.51, 17.64], [21.56, 17.58], [22.51, 18.27], [22.54, 18.23], [23.01, 17.59], [23.17, 17.37], [23.18, 17.38], [23.28, 17.23], [23.31, 17.19], [23.28, 17.17], [23.87, 16.36], [23.9, 16.31], [23.93, 16.27], [22.97, 15.58], [25.27, 12.64], [25.53, 12.3], [25.65, 12.16], [19.18, 6.73], [19.13, 6.79], [17.32, 5.26], [12.04, 0.83], [12.0, 0.88], [11.18, 0.2], [11.02, 0.39], [10.92, 0.31], [10.55, 0.0], [8.94, 2.13], [8.83, 2.05], [8.82, 2.05], [8.69, 2.23], [8.81, 2.32], [6.72, 5.11], [6.62, 5.04]], "plate_area": 328.87, "cores": [{"type": "elevator", "polygon": [[12.04, 20.14], [12.89, 18.98], [11.3, 17.82], [10.45, 18.98]]}, {"type": "shaft", "polygon": [[5.96, 17.77], [11.07, 21.48], [11.24, 21.24], [6.14, 17.53]]}, {"type": "staircase", "polygon": [[6.83, 17.84], [8.55, 19.09], [10.1, 16.95], [8.39, 15.7]]}, {"type": "shaft", "polygon": [[9.69, 19.92], [11.33, 21.12], [11.91, 20.33], [10.27, 19.13]]}, {"type": "shaft", "polygon": [[6.23, 17.4], [6.64, 17.71], [8.2, 15.56], [7.3, 14.91], [5.61, 17.23], [5.62, 17.23], [5.6, 17.26], [5.89, 17.47], [6.05, 17.26], [6.24, 17.39]]}], "programme": [{"unit_index": 0, "rooms": 3.5, "net_area": 95}, {"unit_index": 1, "rooms": 1.5, "net_area": 36}, {"unit_index": 2, "rooms": 1.5, "net_area": 37}, {"unit_index": 3, "rooms": 2.5, "net_area": 63}]}

json.dump(inp, open('/home/agent/work/input.json','w'))

P = Polygon(inp['outline'])
print('area', P.area, 'bounds', P.bounds)

# main directions: edges >= some length, cluster modulo 90
edges = []
pts = inp['outline']
total = 0
for i in range(len(pts)):
    a, b = pts[i], pts[(i+1)%len(pts)]
    L = math.hypot(b[0]-a[0], b[1]-a[1])
    ang = math.degrees(math.atan2(b[1]-a[1], b[0]-a[0])) % 90
    edges.append((L, ang, a, b))
    total += L
print('perimeter', total)
for L, ang, a, b in sorted(edges, reverse=True)[:20]:
    print(f'len {L:6.2f} ang {ang:6.2f} {a} -> {b}')

# cluster
clusters = []
for L, ang, a, b in edges:
    for c in clusters:
        d = abs(ang - c['ang'])
        d = min(d, 90-d)
        if d <= 5:
            c['len'] += L
            c['ang'] = (c['ang']*c['n'] + ang)/(c['n']+1) if False else c['ang']
            c['n'] += 1
            break
    else:
        clusters.append({'ang': ang, 'len': L, 'n': 1})
for c in sorted(clusters, key=lambda c:-c['len']):
    if c['len'] >= 0.10*total:
        print('MAIN', c, c['len']/total)

# rotate outline so main direction is axis-aligned
best = max(clusters, key=lambda c: c['len'])
ang = best['ang']
print('rotate by', -ang)
import shapely.affinity as aff
R = aff.rotate(P, -ang, origin=(0,0))
print('rotated bounds', R.bounds)
for c in inp['cores']:
    Q = Polygon(c['polygon'])
    QR = aff.rotate(Q, -ang, origin=(0,0))
    print(c['type'], 'rot bounds', [round(v,2) for v in QR.bounds], 'area', round(QR.area,2))
json.dump({'angle': ang}, open('/home/agent/work/rot.json','w'))
