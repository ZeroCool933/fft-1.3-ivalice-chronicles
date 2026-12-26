# ivalice_txt.py: text files of PS1 (original A, 1.3 B) and Classic (C) as sections of strings (bytes, without the end mark)
import sys,struct
from pac import Pac,G; from texto import BASE
def unz(d,i0,i1,arg):                     # one section, back references opened: length 4..35, distance up to 8191 without the FE/FF low bytes
    o=bytearray(); src=d
    i=i0; pos=[]                          # the distance counts in the packed bytes
    def one(i,depth=0):
        c=d[i]
        if 0xf0<=c<=0xf3 and i+2<len(d):
            n=((c&3)<<3)+(d[i+1]>>5)+4; j=((d[i+1]&31)<<8)+d[i+2]; j-=j//256*2; r=bytearray(); k=i-j; end=k+n
            if k<0x80: return b"<?>",3
            r+=d[k:end]; return bytes(r),3
        n=arg(d,i); return d[i:i+n],n
    while i<i1: b,n=one(i); o+=b; i+=n
    return bytes(o)
def arg(d,i):
    c=d[i]
    return 2 if 0xd0<=c<=0xdf or c in(0xe2,0xe3,0xe6,0xe7,0xe8,0xec,0xee) else 1
def split(s):                              # strings end with FE; arguments may be FE-free, so a plain split is enough
    r=[]; cur=bytearray(); i=0
    while i<len(s):
        if s[i]==0xfe: r.append(bytes(cur)); cur=bytearray(); i+=1; continue
        n=arg(s,i); cur+=s[i:i+n]; i+=n
    if cur: r.append(bytes(cur))
    return r
def sections(d,packed):
    h=list(struct.unpack_from('<32I',d,0)); r=[]
    for k in range(32):
        a=h[k]+0x80; e=min([x+0x80 for x in h if x>h[k]]+[len(d)])
        s=d[a:e] if h[k]!=max(h) or k==h.index(max(h)) else b''
        r.append(split(unz(d,a,e,arg) if packed else s) if s else [])
    return r,h
SHOW={**BASE,0x88:' ',0xf8:'\\n',0x8b:','}
def txt(b,ex=SHOW):
    o='';i=0
    while i<len(b):
        c=b[i]; n=arg(b,i); k=c if n==1 else (c<<8|b[i+1] if i+1<len(b) else c); o+=ex.get(k,f'<{k:x}>'); i+=n
    return o
_p=None
def classic(n):
    global _p
    if not _p: _p=Pac(G+'data/classic/0002.en.pac')
    return _p.read('text_sys/'+n)
FILES={'EVENT/WORLD.LZW':'0039_event_world.lzw','EVENT/ATCHELP.LZW':'0036_event_atchelp.lzw','EVENT/HELP.LZW':'0042_event_help.lzw','EVENT/WLDHELP.LZW':'0043_event_wldhelp.lzw',
 'EVENT/OPEN.LZW':'0040_event_open.lzw','EVENT/SAMPLE.LZW':'0038_event_sample.lzw','EVENT/JOIN.LZW':'0041_event_join.lzw'}
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8',errors='replace')
    from disc import Disc; a,b=Disc(),Disc('work/fft-1.3.bin')
    for f,c in FILES.items():
        A,_=sections(a.read(f),1); B,_=sections(b.read(f),1); C,_=sections(classic(c),0); print('==',f)
        for k in range(32):
            if A[k] or C[k]:
                ch=sum(x!=y for x,y in zip(A[k],B[k])); t=lambda L:next((txt(x)[:38] for x in L[1:] if len(x)>3),'')
                print(f'{k:2} n {len(A[k]):4}/{len(B[k]):4}/{len(C[k]):4} cambian {ch:4} A {t(A[k])!r} C {t(C[k])!r}')
