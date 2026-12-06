import zlib,struct
def write_png(fn,img):  # img: list of rows of (r,g,b)
    h=len(img); w=len(img[0])
    raw=b''.join(b'\x00'+bytes([c for px in row for c in px]) for row in img)
    def chunk(t,d): 
        c=struct.pack('>I',len(d))+t+d; return c+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
    open(fn,'wb').write(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw,9))+chunk(b'IEND',b''))
