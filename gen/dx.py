import paths
import sys,struct
from capstone import *
G=paths.GAME+'FFT_classic.exe'; E=open(G,'rb').read(); B=0x140000000
SEC=[(0x1000,0x400,0x4d4e00),(0x4d6000,0x4d5200,0x134600),(0x60b000,0x609800,0xf6400),(0x396a000,0x6ffc00,0x29400)]
off=lambda a:next((a-B-v+f for v,f,n in SEC if v<=a-B<v+n),None); va=lambda o:next(v+o-f for v,f,n in SEC if f<=o<f+n)+B
md=Cs(CS_ARCH_X86,CS_MODE_64)
P=E[0x6ffc00:0x6ffc00+0x29268]; FN=sorted(set(struct.unpack_from('<II',P,i)[:2] for i in range(0,len(P),12)))
def func(a):
    import bisect
    i=bisect.bisect_right(FN,(a-B,1<<33))-1; s,e=FN[i]; return (B+s,B+e) if s<=a-B<e else None
def show(a,n=80,e=None):
    for i,k in enumerate(md.disasm(E[off(a):off(a)+n*9],a)):
        if i>=n or (e and k.address>=e): break
        print(f'{k.address:x} {k.mnemonic} {k.op_str}')
def calls(t):
    r=[]; T=E[0x400:0x4d5200]; p=T.find(b'\xe8')
    while p>=0:
        if p+5<=len(T) and B+0x1000+p+5+struct.unpack_from('<i',T,p+1)[0]==t: r.append(B+0x1000+p)
        p=T.find(b'\xe8',p+1)
    return r
def refs(t):
    r=[]; T=E[0x400:0x4d5200]
    for p in range(len(T)-4):
        if T[p+3] in(0,1,2,3,0xff,0xfe,0xfd) and B+0x1000+p+4+struct.unpack_from('<i',T,p)[0]==t: r.append(B+0x1000+p)
    return r
