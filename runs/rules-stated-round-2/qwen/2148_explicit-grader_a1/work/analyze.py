import json, math

inp = json.load(open('/home/agent/work/prompt.md')) if False else None
# input data pasted
data = json.loads(open('/home/agent/work/input.json').read())
c40, s40 = math.cos(math.radians(40)), math.sin(math.radians(40))
# a = long axis (S), b = cross axis (T)
def to_ST(p):
    x, y = p
    s = s40*x - c40*y + 19.8
    t = c40*x + s40*y - 16.5
    return (round(s,3), round(t,3))
def to_XY(p):
    S, T = p
    s, t = S-19.8, T+16.5
    x = s40*s + c40*t
    y = -c40*s + s40*t
    return (round(x,2), round(y,2))

print("OUTLINE in S,T:")
for p in data['outline']:
    print(to_ST(p), p)
print("CORES:")
for core in data['cores']:
    poly = core['polygon']
    if isinstance(poly, dict):
        ext = poly['exterior']
    else:
        ext = poly
    print(core['type'], [to_ST(p) for p in ext])
