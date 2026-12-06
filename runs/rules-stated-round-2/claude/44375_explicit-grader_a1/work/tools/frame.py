import json,math
TH=math.radians(3.6)
def tolocal(p):
    x,y=p; c,s=math.cos(TH),math.sin(TH)
    return (x*c-y*s, x*s+y*c)
def toglobal(p):
    x,y=p; c,s=math.cos(-TH),math.sin(-TH)
    return (x*c-y*s, x*s+y*c)
