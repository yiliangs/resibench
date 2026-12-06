import json,math
d=json.load(open('in.json'))
a=math.atan2(11.75,23.69)
# use staircase long side direction for angle
c=d['cores'][1]['polygon']
a=math.atan2(c[2][1]-c[1][1],c[2][0]-c[1][0])+math.pi  # direction (13.95,5.66)->(16.29,6.74)? 
a=math.atan2(16.29-13.95,6.74-5.66); a=math.atan2(6.74-5.66,16.29-13.95)
print(math.degrees(a))
ca,sa=math.cos(a),math.sin(a)
O=(3.58,0.0)
def L(p): x,y=p[0]-O[0],p[1]-O[1]; return (round(x*ca+y*sa,2),round(-x*sa+y*ca,2))
print('outline',[L(p) for p in d['outline']])
for k in d['cores']: print(k['type'],[L(p) for p in k['polygon']])
