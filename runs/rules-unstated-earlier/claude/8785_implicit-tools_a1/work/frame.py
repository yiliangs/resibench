import json,math
D=json.load(open('/home/agent/work/in.json'))
O=(0.0,16.42)
dx,dy=39.34,-16.42
L=math.hypot(dx,dy); ux,uy=dx/L,dy/L; vx,vy=-uy,ux
def toL(p): x,y=p[0]-O[0],p[1]-O[1]; return (round(x*ux+y*uy,3),round(x*vx+y*vy,3))
def toG(p): u,v=p; return (round(O[0]+u*ux+v*vx,2),round(O[1]+u*uy+v*vy,2))
