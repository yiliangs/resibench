from check import report, emit

W = []  # walls local
def w(path, t=0.2): W.append({'path':path,'thickness':t})
L = []
def lab(x,y,typ,u=None):
    d={'at':[x,y],'type':typ}
    if u is not None: d['unit']=u
    L.append(d)
D = []
def door(x,y,kind='room',width=0.85): D.append({'at':[x,y],'width':width,'kind':kind})

# ---- CORRIDOR ----
w([[-1.15,13.44],[8.65,13.44]],0.2)          # band south (unit0 / unit1 west)
w([[0.5,15.1],[8.0,15.1]],0.2)               # band north (unit1)
w([[0.5,13.44],[0.5,15.1]],0.2)              # corridor west end
w([[14.35,13.44],[14.35,17.5]],0.2)          # arm east
w([[12.85,17.5],[14.35,17.5]],0.2)           # arm north
w([[12.85,13.44],[14.35,13.44]],0.2)         # arm south
lab(3.0,14.27,'corridor')
lab(13.6,16.0,'corridor')
lab(10.0,16.2,'corridor')

# ---- demising ----
w([[12.0,8.79],[12.0,13.44]],0.25)           # unit0/unit2 lower
w([[8.0,15.1],[8.0,21.25]],0.25)             # unit1/unit2 upper

# ---- UNIT 0 ----
w([[2.0,9.0],[2.0,13.44]],0.2)               # bedroom0 east
w([[-1.15,9.0],[2.0,9.0]],0.2)               # bedroom0 south / bath0 north
w([[2.0,6.96],[2.0,9.0]],0.2)                # bath0 east
w([[2.0,10.6],[8.5,10.6]],0.0)              # living0/hall0 open
w([[8.5,8.79],[8.5,11.3]],0.2)             # living0 east / kitchen0 west
w([[8.5,11.3],[12.0,11.3]],0.2)             # kitchen0 north / hall0 south
lab(0.4,11.5,'bedroom',0)
lab(-0.2,8.0,'bathroom',0)
lab(4.5,8.5,'living',0)
lab(10.2,10.0,'kitchen',0)
lab(5.0,12.0,'corridor',0)
door(6.5,13.44,'entrance',0.95)
door(2.0,12.0)        # bedroom->hall
door(2.0,8.0)         # bath->living
door(10.0,11.3)       # kitchen->hall

# ---- UNIT 1 ----
w([[4.0,15.1],[4.0,18.0]],0.0)               # living1/hall1 open
w([[4.0,18.0],[4.0,21.25]],0.2)              # living1 east / kitchen,bath
w([[4.0,18.0],[8.0,18.0]],0.2)               # hall1 north
w([[6.0,18.0],[6.0,21.25]],0.2)              # kitchen1/bath1
w([[-1.15,21.25],[8.0,21.25]],0.2)           # tower south
w([[2.0,21.25],[2.0,25.92]],0.2)             # bedA/bedB
lab(1.0,18.0,'living',1)
lab(6.0,16.5,'corridor',1)
lab(5.0,19.6,'kitchen',1)
lab(7.0,19.6,'bathroom',1)
lab(-0.5,23.5,'bedroom',1)
lab(4.5,23.5,'bedroom',1)
door(6.5,15.1,'entrance',0.95)
door(5.0,18.0)        # kitchen->hall
door(7.0,18.0)        # bath->hall
door(0.0,21.25)       # bedA->living
door(3.0,21.25)       # bedB->living

# ---- UNIT 2 ----
w([[14.35,15.1],[14.35,20.95]],0.2)          # hall2/bedA2 east / living2 west
w([[8.0,17.5],[14.35,17.5]],0.2)             # hall2 north / bedA2 south
w([[16.0,6.96],[16.0,13.44]],0.2)            # bedroom2b west / hall2b east
w([[14.35,6.96],[14.35,13.44]],0.2)          # kitchen2,bath2 east / hall2b west
w([[12.0,11.0],[14.35,11.0]],0.2)            # kitchen2 south / bath2 north
w([[12.0,13.44],[14.35,13.44]],0.2)          # kitchen2 north (core/corridor)
w([[14.35,13.44],[16.0,13.44]],0.2)          # hall2b/living2
w([[16.0,13.44],[19.82,13.44]],0.2)          # living2 / bedroom2b
# core rings
w([[9.96,15.3],[11.56,15.3],[11.56,16.87],[9.96,16.87],[9.96,15.3]],0.2)
w([[11.9,15.37],[12.85,15.37],[12.85,17.05],[11.9,17.05],[11.9,15.37]],0.2)
# staircase edge walls
w([[8.65,13.44],[10.75,11.32]],0.2)          # unit0 side
w([[10.75,11.32],[12.85,13.44]],0.2)         # unit2 side
lab(11.0,19.3,'bedroom',2)
lab(17.0,17.5,'living',2)
lab(17.8,10.0,'bedroom',2)
lab(13.0,12.2,'kitchen',2)
lab(13.0,9.9,'bathroom',2)
lab(15.2,10.0,'corridor',2)
door(14.35,16.3,'entrance',0.95)
door(14.35,16.7)      # arm->living2
door(14.35,19.0)      # bedA2->living2
door(17.5,13.44)      # bedroom2b->living2
door(15.0,13.44)      # hall2b->living2
door(16.0,10.0)       # bedroom2b->hall2b
door(14.35,11.6)      # kitchen2->hall2b
door(14.35,10.0)      # bath2->hall2b

if __name__=='__main__':
    report(W,L,D)
    emit(W,L,D)
