import sys,json
from base import *
P2=float(sys.argv[1]) if len(sys.argv)>1 else 14.12
P4=float(sys.argv[2]) if len(sys.argv)>2 else 28.21
# ---- cores
# S1 ring + party A|B
W([(5.97,TOPE),(5.97,7.92),(8.52,7.92),(8.52,TOPE)],0.2)
W([(7.2,BOT),(7.2,7.92)],0.25)
# S3 ring + party E|F
W([(33.78,TOPE),(33.78,7.91),(36.37,7.91),(36.37,TOPE)],0.2)
W([(35.12,BOT),(35.12,7.91)],0.25)
# S2 ring + party C|D below
W([(19.92,TOP),(19.92,6.98),(19.83,6.98),(19.83,6.66),(22.51,6.66),(22.51,6.98),(22.42,6.98),(22.42,TOP)],0.2)
W([(21.17,BOT),(21.17,6.66)],0.25)
# middle party walls
W([(P2,BOT),(P2,TOP)],0.25)
W([(P4,BOT),(P4,TOP)],0.25)
# shaft rings (in B and E)
def ring(x0,y0,x1,y1,t=0.1):
    o=t/2
    W([(x0-o,y0-o),(x1+o,y0-o),(x1+o,y1+o),(x0-o,y1+o),(x0-o,y0-o)],t)
ring(7.35,7.01,7.84,7.17)
ring(34.54,7.0,34.98,7.17)

def endunit(unit,uf,s,xr,xp,ve=8.9):
    # x measured from outline end; u = uf + s*x
    U=lambda x: uf+s*x
    w=lambda pts,t=0.1: W([(U(x),v) for x,v in pts],t)
    w([(4.0,BOT),(4.0,TOPE)])
    w([(4.0,4.2),(xp,4.2)])
    w([(2.0,3.8),(4.0,3.8)],0); w([(2.0,3.8),(2.0,6.2)],0)
    w([(0.15,6.2),(4.0,6.2)])
    w([(0.15,9.4),(4.0,9.4)])
    w([(4.0,10.4),(xr,10.4)])
    w([(5.3,4.2),(5.3,7.87),(xr,7.87)])
    w([(5.3,5.8),(xp,5.8)])
    l=lambda x,v,t: L((U(x),v),t,unit)
    l(1.5,2.0,'living'); l(3.0,5.0,'kitchen'); l(5.5,2.2,'bedroom'); l(2.0,7.8,'bedroom'); l(2.0,11.0,'bedroom')
    l(4.65,7.0,'corridor'); l(4.9,11.5,'bathroom'); l(6.2,5.0,'storeroom'); l(6.2,6.8,'bathroom')
    dd=lambda x,v,wd,k='room': D((U(x),v),wd,k)
    dd(xr,ve,1.0,'entrance'); dd(4.65,4.2,0.8); dd(4.0,5.2,0.9); dd(4.0,7.0,0.8); dd(4.0,9.9,0.8)
    dd(4.65,10.4,0.8); dd(5.3,5.0,0.8); dd(5.3,6.8,0.8)

def midunit(unit,u0,s,n,WL,vn,ve,xs=None):
    # x from lower stair-side boundary (party/under-stair face); u=u0+s*x
    U=lambda x: u0+s*x
    w=lambda pts,t=0.1: W([(U(x),v) for x,v in pts],t)
    w([(-0.1,4.6),(2.8,4.6)])
    w([(2.8,4.6),(WL+0.1,4.6)],0)
    w([(2.8,BOT),(2.8,7.4)])
    w([(n,4.6),(n,vn+0.1)])
    w([(2.8,7.4),(WL+0.1,7.4)])
    w([(3.4,7.4),(3.4,TOP)])
    w([(n-0.1,9.4),(3.4,9.4)])
    l=lambda x,v,t: L((U(x),v),t,unit)
    l(1.4,2.4,'bedroom'); l(4.7,2.4,'living'); l(4.7,6.0,'kitchen'); l(0.65,5.3,'storeroom')
    l(2.05,6.0,'corridor'); l(2.35,10.4,'bathroom'); l((3.4+WL)/2,9.4,'bedroom')
    dd=lambda x,v,wd,k='room': D((U(x),v),wd,k)
    dd(n-0.1,ve,1.0,'entrance'); dd(2.05,4.6,0.8); dd(n,5.3,0.8); dd(2.8,6.4,0.9); dd(3.4,8.4,0.8); dd(2.35,9.4,0.8)

endunit(1,0.0,1,5.97,7.2)
endunit(5,42.3,-1,42.3-36.37,42.3-35.12)
# B: right of S1
midunit(0,7.325,1,8.62-7.325,P2-0.125-7.325,7.82,8.85)
# C: left of S2
midunit(2,21.045,-1,21.045-19.82,21.045-(P2+0.125),6.56,7.6)
# D: right of S2
midunit(3,21.295,1,22.52-21.295,P4-0.125-21.295,6.56,7.6)
# E: left of S3
midunit(4,34.995,-1,34.995-33.68,34.995-(P4+0.125),7.81,8.85)
json.dump(out(),open('layout.json','w'))
