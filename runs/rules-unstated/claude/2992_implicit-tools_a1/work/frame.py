from inp import D
import math
ang=math.atan2(13.88,28.16)
c,s=math.cos(ang),math.sin(ang)
O=(3.57,0.0)
def tol(p):
    x,y=p[0]-O[0],p[1]-O[1]; return (round(x*c+y*s,2), round(-x*s+y*c,2))
def tog(p):
    u,v=p; return (round(O[0]+u*c-v*s,3), round(O[1]+u*s+v*c,3))
if __name__=='__main__':
    print(math.degrees(ang))
    print([tol(p) for p in D['outline']])
    for co in D['cores']: print(co['type'],[tol(p) for p in co['polygon']])
