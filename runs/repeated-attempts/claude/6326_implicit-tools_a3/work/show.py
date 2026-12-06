from geo import *
print('angle',math.degrees(a))
for p in D['outline']: print(p,L(p))
for c in D['cores']:
  print(c['type'],[L(p) for p in c['polygon']])
