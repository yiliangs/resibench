import zlib,struct,numpy as np
def write_png(fn,img):
    h,w,_=img.shape
    raw=b''.join(b'\x00'+img[y].astype(np.uint8).tobytes() for y in range(h))
    def chunk(t,d): 
        c=struct.pack('>I',len(d))+t+d
        return c+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
    open(fn,'wb').write(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b''))
# simple 3x5 font for digits
FONT={'0':['111','101','101','101','111'],'1':['010','110','010','010','111'],'2':['111','001','111','100','111'],'3':['111','001','111','001','111'],'4':['101','101','111','001','001'],'5':['111','100','111','001','111'],'6':['111','100','111','101','111'],'7':['111','001','001','001','001'],'8':['111','101','111','101','111'],'9':['111','101','111','001','111'],'.':['000','000','000','000','010'],'-':['000','000','111','000','000'],' ':['000']*5}
for c in 'abcdefghijklmnopqrstuvwxyz': FONT.setdefault(c,['111','101','111','101','101'])
def text(img,x,y,s,col,sc=2):
    for i,ch in enumerate(s):
        g=FONT.get(ch.lower(),FONT[' '])
        for r,row in enumerate(g):
            for c,v in enumerate(row):
                if v=='1':
                    yy=y+r*sc; xx=x+(i*4+c)*sc
                    img[max(0,yy):yy+sc, max(0,xx):xx+sc]=col
FONT.update({'l':['100','100','100','100','111'],'k':['101','110','100','110','101'],'b':['110','101','110','101','110'],'h':['101','101','111','101','101'],'c':['111','100','100','100','111'],'s':['111','100','111','001','111'],'y':['101','101','010','010','010'],'d':['110','101','101','101','110'],'p':['111','101','111','100','100'],'u':['101','101','101','101','111']})
