import json, math

DATA = json.load(open('/home/agent/work/input.json'))
SLOPE = 0.471
TH = math.atan(SLOPE)
C, S = math.cos(TH), math.sin(TH)

def to_uv(p):
    x, y = p
    return (C*x - S*y, S*x + C*y)

def to_xy(p):
    u, v = p
    return (C*u + S*v, -S*u + C*v)

outline_uv = [to_uv(p) for p in DATA['outline']]
cores_uv = [[to_uv(p) for p in c['polygon']] for c in DATA['cores']]

if __name__ == '__main__':
    print('outline uv:')
    for p, q in zip(DATA['outline'], outline_uv):
        print(f'  {p} -> ({q[0]:.3f}, {q[1]:.3f})')
    print('cores uv:')
    for c in cores_uv:
        us = [p[0] for p in c]; vs = [p[1] for p in c]
        print(f'  u[{min(us):.3f},{max(us):.3f}] v[{min(vs):.3f},{max(vs):.3f}]')
