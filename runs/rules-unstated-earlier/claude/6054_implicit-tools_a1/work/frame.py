import math
O=(0.0,22.76); d=(27.57,-22.76); L=math.hypot(*d); U=(d[0]/L,d[1]/L); V=(-U[1],U[0])
def toL(p): x,y=p[0]-O[0],p[1]-O[1]; return (x*U[0]+y*U[1], x*V[0]+y*V[1])
def toG(q): u,v=q; return (O[0]+u*U[0]+v*V[0], O[1]+u*U[1]+v*V[1])
