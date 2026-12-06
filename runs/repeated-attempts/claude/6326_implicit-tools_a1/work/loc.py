import json, math
d=json.load(open('inp.json'))
th=math.atan2(45.29,15.07)
th=math.atan2(8.49,2.82)
print(math.degrees(th))
c,s=math.cos(th),math.sin(th)
# local: v along long axis (c,s); u along (s,-c) => perpendicular pointing right/down
O=(0.0,3.84)
def L(p):
    x,y=p[0]-O[0],p[1]-O[1]
    return (round(x*s-y*c,2), round(x*c+y*s,2))
print('outline'); 
for p in d['outline']: print(p, L(p))
for co in d['cores']:
    print(co['type'], [L(p) for p in co['polygon']])
