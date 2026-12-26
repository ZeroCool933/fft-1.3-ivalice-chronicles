# names of 1.3 per kind, from every copy in the disc; says when copies disagree
import sys; from ivalice_txnorm import *; from disc import Disc; from texto import raw
a,b=Disc(),Disc('work/fft-1.3.bin'); W=[d.read('WORLD/WORLD.BIN') for d in(a,b)]
SRC={'trabajo':(6,0x8018e938,160),'grupo':(22,0x8018e4e8,227),'habilidad':(14,0x8018eebc,512),'objeto':(7,None,256)}
L=[[sections(d.read(f),1)[0] for d in(a,b)] for f in('EVENT/WORLD.LZW','EVENT/SAMPLE.LZW')]
def copies(kind):
    k,at,n=SRC[kind]; r=[[[plain(s) for s in L[0][d][k]] for d in(0,1)]]
    if at: r.append([[plain(s) for s in raw(w,at,n)] for w in W])
    return r
def names(kind):                          # row -> (original, 1.3) for the rows 1.3 renames in any copy
    o={}
    for c in copies(kind):
        for i,(x,y) in enumerate(zip(*c)):
            if x.strip()!=y.strip() and y.strip(): o.setdefault(i,[x.strip()]).append(y.strip())
    return o
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8',errors='replace')
    from ivalice_txt import classic,split,txt
    C={'trabajo':'9999_sys_jobn.mes','grupo':'9999_sys_commandn.mes','habilidad':'9999_sys_abilityn.mes'}
    for k in SRC:
        o=names(k); cl=split(classic(C[k])) if k in C else sections(classic('0039_event_world.lzw'),0)[0][7]
        print('==',k,len(o),'filas; Classic tiene',len(cl))
        print('; '.join(f'{i}:{v[0]}>{"!!".join(dict.fromkeys(v[1:]))}[{txt(cl[i]) if i<len(cl) else "-"}]' for i,v in sorted(o.items())))
    for k in(16,26,23,29,24,10):
        for i,(x,y) in enumerate(zip(L[0][0][k],L[0][1][k])):
            if flat(plain(x))!=flat(plain(y)) and k!=23: print(k,i,flat(plain(x))[:80],'->',flat(plain(y))[:80])
