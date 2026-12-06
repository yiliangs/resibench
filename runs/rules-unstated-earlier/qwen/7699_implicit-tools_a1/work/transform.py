import json, math
from shapely.geometry import Polygon

data = json.load(open('/home/agent/work/input.json'))
TH = math.radians(23.7)
C, S = math.cos(TH), math.sin(TH)

def fwd(p):
    x, y = p
    return (round(x*C + y*S, 2), round(-x*S + y*C, 2))

def inv(p):
    t, s = p
    return (round(t*C - s*S, 2), round(t*S + s*C, 2))

out = [fwd(p) for p in data['outline']]
print('OUTLINE (t,s):')
print(out)

# simplify: drop vertices that create jogs < 0.35 in rectilinear frame
def simplify(pts, tol=0.35):
    # remove consecutive duplicate-ish and tiny jogs
    pts = pts[:]
    changed = True
    while changed:
        changed = False
        n = len(pts)
        for i in range(n):
            a, b, c = pts[(i-1)%n], pts[i], pts[(i+1)%n]
            # if b is within tol of line a-c in both coords sense (small jog)
            # remove b if the two edges a-b and b-c are nearly collinear OR jog tiny
            d1 = (b[0]-a[0], b[1]-a[1]); d2 = (c[0]-b[0], c[1]-b[1])
            l1 = math.hypot(*d1); l2 = math.hypot(*d2)
            if l1 < 1e-9 or l2 < 1e-9:
                pts.pop(i); changed=True; break
            cross = abs(d1[0]*d2[1]-d1[1]*d2[0])/(l1*l2)
            if cross < 0.08:  # nearly collinear
                pts.pop(i); changed=True; break
            if min(l1,l2) < tol:
                # tiny edge: merge by removing b and nudging? just remove b
                pts.pop(i); changed=True; break
    return pts

simp = simplify(out)
print('\nSIMPLIFIED OUTLINE:')
print(simp)
print('n verts', len(simp))

for i, core in enumerate(data['cores']):
    pg = core['polygon']
    if isinstance(pg, dict):
        ext = [fwd(p) for p in pg['exterior']]
        holes = [[fwd(p) for p in h] for h in pg['holes']]
        print(f'\nCORE {i} {core["type"]} ext:', simplify(ext, 0.2))
        for h in holes:
            print('  hole:', simplify(h, 0.2))
    else:
        print(f'\nCORE {i} {core["type"]}:', [fwd(p) for p in pg])
