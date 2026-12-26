# g2d.py : the HD sheet pack of Enhanced (YOX: header, blobs, table of 16-byte rows at [8]). sheet(n) -> bytes; tables of the exe by look
import paths
import struct,zlib,sys
D=open('work/g2d.dat','rb').read(); T,N=struct.unpack_from('<II',D,8)
E=open(paths.GAME+'FFT_enhanced.exe','rb').read()
SEC=[(0x1000,0x400,0x60fc00),(0x611000,0x610000,0x16a400),(0x77c000,0x77a400,0x1a3a00)]
off=lambda r:next(f+r-v for v,f,n in SEC if v<=r<v+n)
HD=struct.unpack_from('<170i',E,off(0x7151f0)); CL=[struct.unpack_from('<II',E,off(0x784690)+8*i) for i in range(170)]; FACE=struct.unpack_from('<206i',E,off(0x714ea0))
row=lambda n:struct.unpack_from('<4I',D,T+16*n)
def sheet(n):
    o,s=row(n)[:2]; b=D[o:o+s]
    return b
if __name__=='__main__':
    for n in(0,1,830,831,1068,1069,1102,1103,2449): r=row(n); print(n,r,D[r[0]:r[0]+24].hex(' '))
