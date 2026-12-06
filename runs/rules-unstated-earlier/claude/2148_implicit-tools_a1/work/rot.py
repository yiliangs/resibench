import json, math
d=json.load(open('input.json'))
a=math.radians(-39.98)
c,s=math.cos(a),math.sin(a)
def R(p): return [round(p[0]*c-p[1]*s,2), round(p[0]*s+p[1]*c,2)]
print("outline")
for p in d['outline']: print(R(p))
for co in d['cores']:
    print(co['type'], [R(p) for p in co['polygon']])
