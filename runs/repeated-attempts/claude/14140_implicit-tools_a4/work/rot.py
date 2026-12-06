from data import D
import math
a=math.atan2(1.96,1.29)
c,s=math.cos(a),math.sin(a)
def to_local(p):
    x,y=p
    return (round(x*s - y*c,2), round(x*c + y*s,2))
def to_global(p):
    X,Y=p
    return (X*s + Y*c, -X*c + Y*s)
if __name__=='__main__':
    print(math.degrees(a))
    print([to_local(p) for p in D['outline']])
    for co in D['cores']:
        print(co['type'],[to_local(p) for p in co['polygon']])
