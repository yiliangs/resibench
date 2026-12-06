import math
from shapely.geometry import LineString, Point
A40=math.radians(40); A45=math.radians(45)
def L(u,v): return (u*math.cos(A40)-v*math.sin(A40), u*math.sin(A40)+v*math.cos(A40))
def R(u,v): return (u*math.cos(A45)-v*math.sin(A45), u*math.sin(A45)+v*math.cos(A45))
def iL(x,y): return (x*math.cos(A40)+y*math.sin(A40), -x*math.sin(A40)+y*math.cos(A40))
def iR(x,y): return (x*math.cos(A45)+y*math.sin(A45), -x*math.sin(A45)+y*math.cos(A45))
JA=(15.8,27.74); JB=(30.32,11.41)
def jL(v):
    "point on J where v_40 = v (global)"
    a=iL(*JA); b=iL(*JB)
    t=(v-a[1])/(b[1]-a[1]); return (JA[0]+t*(JB[0]-JA[0]), JA[1]+t*(JB[1]-JA[1]))
def jR(v):
    a=iR(*JA); b=iR(*JB)
    t=(v-a[1])/(b[1]-a[1]); return (JA[0]+t*(JB[0]-JA[0]), JA[1]+t*(JB[1]-JA[1]))
