import math
from data import D
def rot(p,deg,o=(0,0)):
    a=math.radians(deg);x=p[0]-o[0];y=p[1]-o[1]
    return (x*math.cos(a)-y*math.sin(a), x*math.sin(a)+y*math.cos(a))
