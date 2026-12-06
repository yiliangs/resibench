import json, math
d=json.load(open('inp.json'))
# origin at (28.11,0); u axis toward (0,31.64), v axis toward NE
ox,oy=28.11,0.0
ux,uy=-28.11,31.64; L=math.hypot(ux,uy); ux/=L; uy/=L
# v perpendicular pointing NE: rotate u by -90: (uy,-ux)
vx,vy=uy,-ux
def toL(p): x,y=p[0]-ox,p[1]-oy; return (round(x*ux+y*uy,2), round(x*vx+y*vy,2))
def toG(q): u,v=q; return (ox+u*ux+v*vx, oy+u*uy+v*vy)
if __name__=='__main__':
  print(L, math.degrees(math.atan2(uy,ux)))
  print([toL(p) for p in d['outline']])
  for c in d['cores']: print(c['type'],[toL(p) for p in c['polygon']])
