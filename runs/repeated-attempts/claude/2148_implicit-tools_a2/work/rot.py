import json,math
d=json.load(open('inp.json'))
a=math.atan2(8.9,10.61)
print(math.degrees(a))
c,s=math.cos(a),math.sin(a)
def L(p): x,y=p; return (round(x*c+y*s,2), round(-x*s+y*c,2))
print('outline',[L(p) for p in d['outline']])
for k in d['cores']: 
  pg=k['polygon']; print(k['type'],[L(p) for p in pg])
