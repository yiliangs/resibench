import json, math
d=json.load(open('inp.json'))
# axis u along bar
ux,uy=1.16,2.19; L=math.hypot(ux,uy); ux/=L; uy/=L
vx,vy=-uy,ux  # perpendicular (to the left = NW)
O=(0.34,7.0)
def toL(p): x=p[0]-O[0]; y=p[1]-O[1]; return (round(x*ux+y*uy,2), round(x*vx+y*vy,2))
def toG(q): u,v=q; return (O[0]+u*ux+v*vx, O[1]+u*uy+v*vy)
if __name__=='__main__':
    print('dir',ux,uy)
    for p in d['outline']: print(p, toL(p))
    for c in d['cores']: print(c['type'], [toL(p) for p in c['polygon']])
