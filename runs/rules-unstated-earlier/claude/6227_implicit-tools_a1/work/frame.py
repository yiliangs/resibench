import json,math
d=json.load(open('in.json'))
# angle from short edge (0.41,48.13)->(12.92,55.65)
a=math.atan2(55.65-48.13,12.92-0.41)
print(math.degrees(a))
ox,oy=0,0
def to_local(p):
    x,y=p; return (x*math.cos(a)+y*math.sin(a), -x*math.sin(a)+y*math.cos(a))
for p in d['outline']: print([round(c,2) for c in to_local(p)])
for c in d['cores']:
    print(c['type'],[[round(v,2) for v in to_local(p)] for p in c['polygon']])
