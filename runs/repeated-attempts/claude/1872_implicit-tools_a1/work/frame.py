import json,math
from shapely.geometry import Polygon
d=json.load(open('input.json'))
O=(0.0,31.64); A=(28.11,0.0)
L=math.hypot(A[0]-O[0],A[1]-O[1]); u=((A[0]-O[0])/L,(A[1]-O[1])/L); v=(-u[1],u[0])
if v[0]<0: v=(-v[0],-v[1])
def tl(p): x,y=p[0]-O[0],p[1]-O[1]; return (round(x*u[0]+y*u[1],2), round(x*v[0]+y*v[1],2))
def tg(q): s,t=q; return (round(O[0]+s*u[0]+t*v[0],3), round(O[1]+s*u[1]+t*v[1],3))
