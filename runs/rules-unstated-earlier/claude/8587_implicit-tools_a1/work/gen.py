import json, math
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
D=json.load(open('inp.json'))
th=math.atan2(-9.57,31.04); C,S=math.cos(th),math.sin(th)
def G(U,V):
    xl,yl=U-4.78,V+13.58
    return [round(xl*C-yl*S,2), round(xl*S+yl*C,2)]
def L(p):
    x,y=p; return (x*C+y*S+4.78, -x*S+y*C-13.58)
OUT=Polygon(D['outline']); OUTL=Polygon([L(p) for p in D['outline']])
FAC=0.3
def ext(U):  # facade mid V at south/north for given U
    ln=LineString([(U,-5),(U,20)]).intersection(OUTL)
    ys=[c[1] for c in ln.coords] if ln.geom_type=='LineString' else [c[1] for g in ln.geoms for c in g.coords]
    return min(ys)+0.15, max(ys)-0.15
def extU(V):
    ln=LineString([(-5,V),(60,V)]).intersection(OUTL)
    xs=[c[0] for c in ln.coords] if ln.geom_type=='LineString' else [c[0] for g in ln.geoms for c in g.coords]
    return min(xs)+0.15, max(xs)-0.15
walls=[];labels=[];doors=[]
def W(pts,t=0.1): walls.append({"path":[G(*p) for p in pts],"thickness":t})
def Lb(U,V,typ,unit=None):
    d={"at":G(U,V),"type":typ}
    if unit is not None: d["unit"]=unit
    labels.append(d)
def Dr(U,V,w=0.8,kind="room"): doors.append({"at":G(U,V),"width":w,"kind":kind})
def VS(U): return ext(U)[0]
def VN(U): return ext(U)[1]

P=json.load(open('params.json'))
B1,B2=P['B1'],P['B2']
PT=0.25
# spine walls
W([(6.69,VS(6.69)),(6.69,VN(6.69))],0.3)
W([(11.29,VS(11.29)),(11.29,9.1),(9.77,9.1),(9.77,VN(9.77))],0.3)
W([(22.9,VS(22.9)),(22.9,VN(22.9))],0.3)
W([(27.47,VS(27.47)),(27.47,9.1),(25.95,9.1),(25.95,VN(25.95))],0.3)
W([(37.56,VS(37.56)),(37.56,9.1),(39.08,9.1),(39.08,VN(39.08))],0.3)
W([(42.18,VS(42.18)),(42.18,VN(42.18))],0.3)
for b in (B1,B2): W([(b,VS(b)),(b,VN(b))],PT)
Lb(8.6,3.0,"corridor");Lb(24.9,3.0,"corridor");Lb(40.2,3.0,"corridor")
EW,EE=extU(3.0)
units=[dict(c=6.69,cp=6.69,f=EW,**P['u'][0]),
       dict(c=11.29,cp=9.77,f=B1,**P['u'][1]),
       dict(c=22.9,cp=22.9,f=B1,**P['u'][2]),
       dict(c=27.47,cp=25.95,f=B2,**P['u'][3]),
       dict(c=37.56,cp=39.08,f=B2,**P['u'][4]),
       dict(c=42.18,cp=42.18,f=EE,**P['u'][5])]
for i,u in enumerate(units):
    c,cp,f=u['c'],u['cp'],u['f']; d=1 if f>c else -1
    yA,yB,yC=u['yA'],u['yB'],u['yC']
    xc=c+d*u['cw']
    xb=cp+d*u['bw'] if cp==c else xc
    # corridor/living wall + zero wall kitchen/living
    yK=u.get('yK',yA)
    W([(c,yK),(xc,yK)],0.1); W([(xc,yA),(f,yA)],0)
    W([(xc,yK),(xc,yC)],0.1)
    W([(xc,yB),(f,yB)],0.1)
    W([(cp,yC),(xb,yC)],0.1)
    if xb!=xc: W([(xb,yC),(xb,VN(xb))],0.1)
    else: W([(xc,yC),(xc,VN(xc))],0.1)
    bx0=cp
    if cp!=c:
        W([(c,9.1),(c,yC)],0.1)
        Lb((cp+c)/2,(9.1+yC)/2,"storeroom",i); Dr(c,(9.1+yC)/2,0.7)
    lw,ld=u.get('lw',0),u.get('ld',0)
    if u.get('full'):
        W([(c,0.3+ld),(f,0.3+ld)],0.15); xl=f
        Lb((c+f)/2,0.3+ld/2,"balcony",i); Dr((c+f)/2,0.3+ld,0.9)
    elif lw:
        xl=f-d*lw
        W([(xl,VS(xl)),(xl,0.3+ld),(f,0.3+ld)],0.15)
        Lb((xl+f)/2,0.3+ld/2,"balcony",i); Dr(xl,0.3+ld/2,0.9)
    Lb((c+xc)/2,(yK+yC)/2,"corridor",i)
    Lb((c+(xl if lw and not u.get("full") else f))/2,(0.3+(ld if u.get("full") else 0)+yA)/2,"living",i)
    Lb((xc+f)/2,(yA+yB)/2,"kitchen",i)
    Lb((xb+f)/2,(yC+VN(f-d*0.5))/2,"bedroom",i)
    Lb((bx0+xb)/2,(yC+VN((bx0+xb)/2))/2-0.1,"bathroom",i)
    Dr(c,yK+0.75,1.0,"entrance")
    Dr((c+xc)/2,yK,0.9)
    Dr(xc,(yB+yC)/2,0.8)
    Dr((c+xc)/2,yC,0.8)
out={"facade":FAC,"walls":walls,"labels":labels,"doors":doors}
json.dump(out,open('layout.json','w'))
