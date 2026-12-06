from frame import toW
walls=[];labels=[];doors=[]
def W(path,t=0.1): walls.append({'path':[list(toW(p)) for p in path],'thickness':t})
def L(at,typ,unit=None):
    l={'at':list(toW(at)),'type':typ}
    if unit is not None: l['unit']=unit
    labels.append(l)
def D(at,w=0.8,kind='room'): doors.append({'at':list(toW(at)),'width':w,'kind':kind})
def out(): return {'facade':0.3,'walls':walls,'labels':labels,'doors':doors}
TOP=11.49; TOPE=12.75; BOT=0.15
