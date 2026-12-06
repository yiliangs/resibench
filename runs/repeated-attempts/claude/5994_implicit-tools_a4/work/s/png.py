import zlib,struct
import numpy as np
def write_png(fn, arr):  # arr HxWx3 uint8
    h,w,_=arr.shape
    raw=b''.join(b'\x00'+arr[y].tobytes() for y in range(h))
    def chunk(t,d): 
        c=struct.pack('>I',len(d))+t+d
        return c+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
    open(fn,'wb').write(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw,6))+chunk(b'IEND',b''))
