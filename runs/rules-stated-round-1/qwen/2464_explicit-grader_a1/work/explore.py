import json, math

data = json.loads(open('/home/agent/work/prompt.md').read().split('```json')[1].split('```')[0])
outline = data['outline']
cores = data['cores']

# find main direction from longest edges
edges = []
n = len(outline)
for i in range(n):
    x1,y1 = outline[i]; x2,y2 = outline[(i+1)%n]
    L = math.hypot(x2-x1,y2-y1)
    ang = math.degrees(math.atan2(y2-y1,x2-x1)) % 180
    edges.append((L,ang,i))
edges.sort(reverse=True)
for e in edges[:12]:
    print("edge len %.2f ang %.2f idx %d" % e)

# main angle: weighted by long edges near 24.5
ang = math.radians(24.51)
c,s = math.cos(ang), math.sin(ang)
def rot(p):
    x,y = p
    return (x*c+y*s, -x*s+y*c)

print("\nRotated outline (u,v):")
for p in outline:
    u,v = rot(p)
    print("%.2f %.2f" % (u,v))

print("\nRotated cores:")
for core in cores:
    poly = core['polygon']
    if isinstance(poly, dict): poly = poly['exterior']
    print(core['type'], ["%.2f,%.2f" % rot(p) for p in poly])

us = [rot(p)[0] for p in outline]; vs = [rot(p)[1] for p in outline]
print("\nu range %.2f..%.2f  v range %.2f..%.2f" % (min(us),max(us),min(vs),max(vs)))
