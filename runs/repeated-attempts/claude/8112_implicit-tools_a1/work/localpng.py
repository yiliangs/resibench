import json,sys,math
from shapely import affinity
from shapely.geometry import Point
import evalr, geo
L=json.load(open('layout.json')); parts,_=evalr.evaluate(L,verbose=False)
th=math.degrees(geo.th)
f=lambda g: affinity.rotate(affinity.translate(g,-geo.X0,-geo.Y0),-th,origin=(0,0))
lp=[affinity.translate(f(p),1,1) for p in parts]
def tp(pt): q=f(Point(pt)); return [q.x+1,q.y+1]
L2=dict(L); L2['labels']=[dict(l,at=tp(l['at'])) for l in L['labels']]; L2['doors']=[dict(d,at=tp(d['at'])) for d in L['doors']]
evalr.O=[[0,0],[38,0],[38,15],[0,15]]
evalr.png(L2,lp,sys.argv[1],scale=25)
