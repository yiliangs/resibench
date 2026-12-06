import json, math
d=json.load(open('in.json'))
A=math.radians(36.04)
c,s=math.cos(A),math.sin(A)
def toL(p): x,y=p; return (round(x*c+y*s,2), round(-x*s+y*c,2))
def toW(p): x,y=p; return (round(x*c-y*s,2), round(x*s+y*c,2))
if __name__=='__main__':
    print('outline'); 
    for p in d['outline']: print(toL(p))
    for co in d['cores']:
        print(co['type'],[toL(p) for p in co['polygon']])
