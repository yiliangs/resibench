from inp import *
F=0.4
W=[];L=[];D=[]
def wall(pts,t): W.append({"path":[list(to_g(p)) for p in pts],"thickness":t})
def lab(p,t,u=None):
    x={"at":list(to_g(p)),"type":t}
    if u is not None: x["unit"]=u
    L.append(x)
def door(p,w,k="room"): D.append({"at":list(to_g(p)),"width":w,"kind":k})
# main body
dem=[8.27,12.1,15.9,19.77]
for u in dem: wall([(u,-1.7),(u,10.28)],0.3)
wall([(23.53,-1.7),(23.53,4.615),(23.53,10.22)],0.22)
wall([(5.0,10.28),(12.15,10.28),(23.53,10.22)],0.25)   # gallery wall
wall([(4.5,7.72),(23.53,7.72)],0.25)                     # shaft wall
wall([(4.5,5.4),(23.53,5.4)],0)                          # kitchen/living
strips=[(4.73,8.27,6.75,'W'),(8.27,12.1,9.8,'E'),(12.1,15.9,14.4,'W'),(15.9,19.77,17.47,'E'),(19.77,23.53,22.05,'W')]
for i,(a,b,p,s) in enumerate(strips):
    vg=10.28 if (a+b)/2<12.15 else 10.25
    wall([(p,7.72),(p,vg)],0.1)
    if s=='W': hall=(p+0.05,b-0.15); bath=(a+0.1,p-0.05)
    else: hall=(a+0.15,p-0.05); bath=(p+0.05,b-0.15)
    hc=round((hall[0]+hall[1])/2,2); bc=round((bath[0]+bath[1])/2,2)
    lab((hc,9.0),'corridor',i); lab((bc,9.0),'bathroom',i)
    lab(((a+b)/2,6.5),'kitchen',i); lab(((a+b)/2,2.0),'living',i)
    door((hc,vg),0.9,'entrance'); door((hc,7.72),0.9); door((p,8.55),0.8)
wall([(8.27,6.03),(8.85,6.03)],0.42)
# unit 5
wall([(23.53,4.615),(26.135,4.615),(26.135,6.0)],0.25)  # stair
wall([(23.53,2.74),(26.0,2.74)],0.25)                    # shaft wall
wall([(26.0,0.85),(26.0,2.74)],0.12)
wall([(23.53,0.85),(26.0,0.85)],0.12)
wall([(26.0,-1.75),(26.0,0.85)],0)
wall([(26.0,1.5),(30.85,1.5)],0.12)
wall([(27.35,1.5),(27.35,5.9)],0.12)
lab((24.8,3.6),'corridor',5); lab((24.8,1.8),'bathroom',5); lab((24.8,-0.4),'kitchen',5)
lab((28.4,-3.5),'living',5); lab((29.0,3.6),'bedroom',5)
door((24.8,4.615),0.9,'entrance'); door((26.0,2.08),0.8); door((26.68,1.5),0.9); door((27.35,3.3),0.8)
lab((24.45,11.65),'corridor')
out={"facade":F,"walls":W,"labels":L,"doors":D}
json.dump(out,open('layout.json','w'))
