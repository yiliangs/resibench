import json, math

DATA = json.load(open('/home/agent/work/input.json'))

# main direction: fit from long edges
s = 0.1595  # dx/dy of long axis
n = math.hypot(1.0, s)
U = (1.0/n, -s/n)   # short axis (west->east)
V = (s/n, 1.0/n)    # long axis (south->north)

def to_local(p):
    return (p[0]*U[0]+p[1]*U[1], p[0]*V[0]+p[1]*V[1])

def to_global(q):
    u, v = q
    return (u*U[0]+v*V[0], u*U[1]+v*V[1])

if __name__ == '__main__':
    print("cores in local coords:")
    for c in DATA['cores']:
        pts = [to_local(p) for p in c['polygon']]
        us = [p[0] for p in pts]; vs = [p[1] for p in pts]
        print(c['type'], 'u[%.3f,%.3f] v[%.3f,%.3f]' % (min(us), max(us), min(vs), max(vs)))
        print('   ', [(round(a,3), round(b,3)) for a,b in pts])
    print("outline local:")
    loc = [to_local(p) for p in DATA['outline']]
    print([(round(a,2), round(b,2)) for a,b in loc])
