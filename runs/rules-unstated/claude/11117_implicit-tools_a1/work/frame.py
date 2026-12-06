import json, math
d=json.load(open('inp.json'))
# axes
ux=(12.94-42.35, 55.25-7.76); L=math.hypot(*ux); U=(ux[0]/L,ux[1]/L)
V=(-U[1],U[0])  # perpendicular
O=(42.35,7.76)
def toL(p): dx,dy=p[0]-O[0],p[1]-O[1]; return (round(dx*U[0]+dy*U[1],2), round(dx*V[0]+dy*V[1],2))
def toG(q): return (O[0]+q[0]*U[0]+q[1]*V[0], O[1]+q[0]*U[1]+q[1]*V[1])
if __name__=='__main__':
    print(U,V)
    for p in d['outline']: print(p, toL(p))
    for c in d['cores']:
        print(c['type'], [toL(p) for p in c['polygon']])
