import json, math
d=json.load(open('inp.json'))
# axis along staircase long edge
ax=(9.39-8.1, 10.43-8.47); L=math.hypot(*ax); ux=(ax[0]/L, ax[1]/L); vx=(-ux[1],ux[0])
print('u',ux,'v',vx, math.degrees(math.atan2(ux[1],ux[0])))
O=(0,6.64)
def tl(p): x,y=p[0]-O[0],p[1]-O[1]; return (round(x*ux[0]+y*ux[1],2), round(x*vx[0]+y*vx[1],2))
print('outline'); 
for p in d['outline']: print(p, tl(p))
for c in d['cores']: print(c['type'], [tl(p) for p in c['polygon']])
