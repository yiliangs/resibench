import json, math
from shapely.geometry import Polygon, box
from shapely.ops import unary_union, transform

data = json.load(open('/home/agent/work/input.json'))
outline = Polygon(data['outline'])
O = (0.0, 8.6)
dx, dy = 14.9, 11.3
L = math.hypot(dx, dy)
u = (dx / L, dy / L)
n = (u[1], -u[0])

def st(p):
    vx, vy = p[0]-O[0], p[1]-O[1]
    return (vx*u[0]+vy*u[1], vx*n[0]+vy*n[1])
def xy(s,t):
    return (O[0]+s*u[0]+t*n[0], O[1]+s*u[1]+t*n[1])

# work in (s,t) frame: transform outline
def to_st(geom):
    return transform(lambda x,y,z=None: st((x,y)), geom)

inner = outline.buffer(-0.2, join_style=2)
inner_st = to_st(inner)
cores_st = [to_st(Polygon(c['polygon'])) for c in data['cores']]
print('inner area', inner_st.area)
print('inner bounds (s,t)', inner_st.bounds)

# slice inner by s ranges, full width, subtract cores
def slice_area(s0,s1):
    b = box(s0,-5,s1,20)
    g = inner_st.intersection(b)
    for c in cores_st:
        g = g.difference(c)
    return g.area

ranges = {
 'unit0 s[0,8.55]': (0,8.55),
 'stair1 gap s[8.55,10.94]': (8.55,10.94),
 'mid s[10.94,26.08]': (10.94,26.08),
 'stair2 gap s[26.08,28.51]': (26.08,28.51),
 'unit3 s[28.51,37.1]': (28.51,37.1),
}
for k,(a,b) in ranges.items():
    print(k, round(slice_area(a,b),2))

# mid split scan
print('--- mid split ---')
for smid in [17,17.5,18,18.5,19]:
    print('smid',smid,'unit1',round(slice_area(10.94,smid),2),'unit2',round(slice_area(smid,26.08),2))
