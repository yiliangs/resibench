import json, math

DATA = json.load(open('/home/agent/work/prompt_data.json'))

# local frame: origin at bottom-left corner, u along long axis, v across
O = (0.13, 9.13)
d = (35.13, -9.11)
L = math.hypot(*d)
du = (d[0]/L, d[1]/L)
dv = (-du[1], du[0])

def to_local(p):
    x, y = p[0]-O[0], p[1]-O[1]
    return (x*du[0]+y*du[1], x*dv[0]+y*dv[1])

def to_global(p):
    u, v = p
    return (O[0]+u*du[0]+v*dv[0], O[1]+u*du[1]+v*dv[1])

if __name__ == '__main__':
    print('du,dv', du, dv)
    print('outline local:')
    for p in DATA['outline']:
        u, v = to_local(p)
        print(f'  ({u:6.2f}, {v:6.2f})   global {p}')
    for c in DATA['cores']:
        print(c['type'])
        poly = c['polygon']
        if isinstance(poly, dict):
            poly = poly['exterior']
        for p in poly:
            u, v = to_local(p)
            print(f'  ({u:6.2f}, {v:6.2f})')
