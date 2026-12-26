# enh.py: same helpers as dx.py for FFT_enhanced.exe, and sites(a): where a piece of Classic code is in Enhanced (addresses ignored)
import sys,struct,bisect,re
from capstone import *
from capstone.x86 import *
from pac import G
B=0x140000000; md=Cs(CS_ARCH_X86,CS_MODE_64); md.detail=True
class X:
    def __init__(s,name):
        E=s.E=open(G+name,'rb').read(); pe=struct.unpack_from('<I',E,0x3c)[0]; n=struct.unpack_from('<H',E,pe+6)[0]; o=pe+24+struct.unpack_from('<H',E,pe+20)[0]
        s.S=[struct.unpack_from('<IIII',E,o+40*i+8) for i in range(n)]; s.names=[E[o+40*i:o+40*i+8].strip(b'\0').decode() for i in range(n)]
        pd=s.S[s.names.index('.pdata')]; s.F=sorted(set(struct.unpack_from('<II',E,pd[3]+i) for i in range(0,pd[0]//12*12,12)))
    def off(s,a): return next((a-B-v+f for vs,v,rs,f in s.S if v<=a-B<v+rs),None)
    def va(s,o): return next(v+o-f for vs,v,rs,f in s.S if f<=o<f+rs)+B
    def b(s,a,n): return s.E[s.off(a):s.off(a)+n]
    def func(s,a):
        i=bisect.bisect_right(s.F,(a-B,1<<33))-1; x,y=s.F[i]
        if x<=a-B<y: return (B+x,B+y)
        t=s.S[0]; T=s.E; o=s.off(a); p=T.rfind(b'\xcc',B and s.off(B+y),o)+1 or s.off(B+y); q=T.find(b'\xcc',o); return (s.va(p),s.va(q))   # small functions without a record
    def dis(s,a,n): return list(md.disasm(s.b(a,n),a))
    def show(s,a,e,mark=()): 
        for k in s.dis(a,e-a): print(('> ' if k.address in mark else '  ')+f'{k.address:x} {k.mnemonic} {k.op_str}'.replace(' ptr ',''))
C,N=X('FFT_classic.exe'),X('FFT_enhanced.exe')
def mask(x,a,n):                         # bytes with calls, far jumps and rip addresses open
    p=b''
    for k in x.dis(a,n):
        c=bytes(k.bytes); q=[re.escape(c[i:i+1]) for i in range(len(c))]
        rip=any(o.type==X86_OP_MEM and o.mem.base==X86_REG_RIP for o in k.operands); d=k.encoding.disp_offset if rip else (k.encoding.imm_offset if k.group(CS_GRP_JUMP) or k.group(CS_GRP_CALL) else 0)
        z=k.encoding.disp_size if rip else k.encoding.imm_size
        if d:
            for i in range(d,d+z): q[i]=b'[\\s\\S]'
        p+=b''.join(q)
    return p
def sites(a,before=0x30,after=0x30):
    f=C.func(a); I=C.dis(f[0],f[1]-f[0]); r=None
    for w in(1,.7,.45,.25,.15):
        L=[k for k in I if a-before*w<=k.address<a+after*w]; s,e=L[0].address,L[-1].address+L[-1].size
        T=N.E[N.S[0][3]:N.S[0][3]+N.S[0][2]]; r=[B+N.S[0][1]+m.start()+a-s for m in re.finditer(mask(C,s,e-s),T)]
        if r: return w,r
    return 0,[]
def near(a,w=14):                       # same order of instruction names around the place, best 3 of the program
    import pickle,os
    c='work/enh.pkl'
    if not os.path.exists(c):
        m2=Cs(CS_ARCH_X86,CS_MODE_64); L=[]
        for x,y in N.F:
            for ad,sz,mn,op in m2.disasm_lite(N.b(B+x,y-x),B+x): L.append((ad,mn+' '+re.sub(r'0x[0-9a-f]+|\\b\\d+\\b','#',op)))
        pickle.dump(L,open(c,'wb'))
    L=pickle.load(open(c,'rb')); f=C.func(a); I=[(k.address,k.mnemonic+' '+re.sub(r'0x[0-9a-f]+|\\b\\d+\\b','#',k.op_str)) for k in C.dis(f[0],f[1]-f[0])]
    p=max(i for i,(x,_) in enumerate(I) if x<=a); lo=max(0,p-w); W=[t for _,t in I[lo:p+w+1]]; import collections; V=collections.Counter(); idx={}
    for i,t in enumerate(W): idx.setdefault(t,[]).append(i)
    for j,(ad,t) in enumerate(L):
        for i in idx.get(t,()): V[(j-i)]+=1
    return [(n,len(W),hex(L[min(len(L)-1,j+p-lo)][0])) for j,n in V.most_common(3)]
if __name__=='__main__':
    for t in sys.argv[1:]:
        w,r=sites(int(t,16)); print(t,w,len(r),[hex(x) for x in r[:6]],[tuple(map(hex,N.func(x) or ())) for x in r[:2]],'' if len(r)==1 else near(int(t,16)))
