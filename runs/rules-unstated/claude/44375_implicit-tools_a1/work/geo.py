import json,math
from shapely.geometry import Polygon,box
d=json.load(open('inp.json'))
a=math.atan2(-0.87,14.13)
c,s=math.cos(-a),math.sin(-a)
def R(p): x,y=p; return (c*x-s*y,s*x+c*y)
def RB(p): x,y=p; return (c*x+s*y,-s*x+c*y)
O=Polygon([R(p) for p in d['outline']])
st=d['cores'][0]['polygon']
S=Polygon([R(p) for p in st['exterior']],[[R(p) for p in st['holes'][0]]])
L=Polygon([R(p) for p in d['cores'][1]['polygon']])
