import json, math
d=json.load(open('in.json'))
a=math.atan2(7.74,4.08)
c,s=math.cos(a),math.sin(a)
def tol(p): x,y=p; return (round(x*c+y*s,2), round(-x*s+y*c,2))
def tog(q): u,v=q; return (u*c-v*s, u*s+v*c)
