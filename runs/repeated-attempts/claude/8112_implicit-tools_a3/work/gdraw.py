import json
exec(open('verify.py').read().split('# adjacency')[0].replace("print(","(lambda *a,**k:None)("))
from render import render
cols={'living':(250,220,150),'kitchen':(250,170,120),'bedroom':(170,210,250),'bathroom':(150,240,240),'corridor':(220,220,220),'storeroom':(200,180,230),'dining':(240,200,200),'balcony':(180,240,170)}
layers=[(OUT,(80,80,80)),(inner,(255,255,255))]
for k,L in sp.items(): layers.append((geoms[k],(255,255,100) if 'unit' not in L else cols[L['type']]))
for c in cores: layers.append((c,(120,60,60)))
layers.append((wu,(0,0,0)))
for d in J['doors']: layers.append((Point(d['at']).buffer(d['width']/2),(255,0,0) if d['kind']=='room' else (0,160,0)))
render('gplan.png',layers,(-0.5,-0.5,32.5,37),22)
