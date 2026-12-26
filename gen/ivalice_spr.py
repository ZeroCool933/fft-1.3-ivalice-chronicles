# ivalice_spr.py: the 11 battle drawings that 1.3 replaces, for Enhanced: sheets twice the size, colours, portraits.
# plan() -> (places to change [(file place, old, new)], classic files {number: bytes}, extra pieces {key: bytes}); portraits() -> {name in the pack: bytes}
import sys,os,struct,zlib,json,numpy as np; from spr import *; import g2d,pac,tex; from ivalice_dib import A,B,NUM,changed,rows as drows
from pac import Pac,G
COPY={17:28,44:48,59:33,86:151,151:134}                         # the 1.3 drawing is, point by point, another original one that the remake has redrawn
NEW=(18,20,28,33,58,137); FIRST=4096                             # numbers past the 2450 pieces of g2d.dat: the loader serves them itself
SHEET={i:FIRST+2*k for k,i in enumerate(NEW)}; FACE={i:FIRST+64+k for k,i in enumerate(NEW)}; HYOU2=1137
import ivalice_extra as V; from fpk import fpk
HID=tuple(V.NEWDRAW); SHEET.update({i:FIRST+40+2*k for k,i in enumerate(HID)}); FACE.update({i:FIRST+80+k for k,i in enumerate(HID)})   # the hidden jobs: drawn in the classic files, empty in HD
FNUM={i:300+i for i in NEW+(151,)+HID}                               # portrait numbers in our own pack
def scale2(a):                                                  # Scale2x on colour numbers: edges stay clean and no colour is made up
    p=np.pad(a,1,mode='edge'); u,d,l,r,c=p[:-2,1:-1],p[2:,1:-1],p[1:-1,:-2],p[1:-1,2:],a; k=(u!=d)&(l!=r); o=np.empty((a.shape[0]*2,a.shape[1]*2),a.dtype)
    o[0::2,0::2]=np.where(k&(l==u),l,c); o[0::2,1::2]=np.where(k&(u==r),r,c); o[1::2,0::2]=np.where(k&(l==d),l,c); o[1::2,1::2]=np.where(k&(d==r),r,c); return o
def pack4(a): f=a.reshape(-1,2); return (f[:,0]|f[:,1]<<4).astype(np.uint8).tobytes()
def big(a):                                                     # the portrait lies in the sheet as a block of its own: scaled apart, so nothing crosses its border
    o=scale2(a)
    if a.shape[0]==488: o[912:976,160:256]=scale2(a[456:488,80:128])
    return o
def new(i): return dict((c[0],c[5]) for c in changed())[i]
def fill(b):                                                    # a colour row that 1.3 leaves empty takes the main one (its own units ask for some of them)
    p=np.frombuffer(b[:512],'<u2').reshape(16,16).copy()
    for r in range(16):
        if not p[r,1:].any(): p[r]=p[r&8]
    return p.tobytes()+b[512:]
def order(a): return np.vstack([a[:256],a[288:488],a[256:288]])     # the remake keeps the small portrait at the end, after the extra poses
def art(i):
    if i in HID: p,a=load(fpk(V.NEWDRAW[i])); return p,order(a)
    p,a=load(B.read(next(c[3] for c in changed() if c[0]==i))); return p,order(a)
def upright(a): return np.rot90(a[456:488,80:128],1)             # 48 rows of 32
def plan():
    E=bytearray(g2d.E); out=[]; files={}; ex={}
    def put(rva,v):
        o=g2d.off(rva); z=struct.pack('<I',v); out.extend((o+q,g2d.E[o+q],z[q]) for q in range(4) if g2d.E[o+q]!=z[q])
    for i,f,k,g,m,n in changed():
        n+=bytes(-len(n)%2048)
        num,sz=g2d.CL[i]; assert [j for j in range(170) if g2d.CL[j][0]==num]==[i]; files[num]=fill(n)
        if len(n)>sz:
            for t in(0x784690,0x784be0): put(t+8*i+4,len(n))
        put(0x7151f0+4*i,SHEET[i] if i in SHEET else g2d.HD[COPY[i]]); put(0x714ea0+4*i,FACE[i] if i in FACE else g2d.FACE[COPY[i]])
    for i in HID: put(0x7151f0+4*i,SHEET[i]); put(0x714ea0+4*i,FACE[i])
    for i in NEW+HID:
        a=big(art(i)[1]); ex[SHEET[i]]=pack4(a[:512]); ex[SHEET[i]+1]=pack4(a[512:]); ex[FACE[i]]=pack4(a[912:976,160:256])
    sp=B.read('BATTLE/88.SP2'); files[NUM['BATTLE/HYOU2.SP2']]=sp; ex[HYOU2]=pack4(scale2(nib(sp).reshape(256,256)))
    for k,v in ex.items():
        if k<2450: assert len(v)==len(sheet(k))
    return out,files,ex
def remap(): return [(17,28),(44,48),(59,33),(86,151),(186,FNUM[28])]+sorted(FNUM.items())
# ---- portraits
def ground(a,pal):                                                  # the flat colour around the figure, reached from the border
    e=np.concatenate([a[0],a[:16,0],a[:16,-1]]); h=np.bincount(e,minlength=16); q=rgb(pal).astype(int); near=np.abs(q-[168,160,136]).sum(1)+1000*(h<4)
    c=int(near.argmin()) if near.min()<60 else int(h.argmax()); m=np.zeros(a.shape,bool); st=[(y,x) for y in range(a.shape[0]) for x in range(a.shape[1]) if (y in(0,a.shape[0]-1) or x in(0,a.shape[1]-1)) and a[y,x]==c]
    while st:
        y,x=st.pop()
        if m[y,x] or a[y,x]!=c: continue
        m[y,x]=True; st+=[(y+j,x+k) for j,k in((1,0),(-1,0),(0,1),(0,-1)) if 0<=y+j<a.shape[0] and 0<=x+k<a.shape[1]]
    return m
def paint(ix,pal,m):
    v=pal[ix].astype(int); c=np.stack([v&31,v>>5&31,v>>10&31],-1); c=(c<<3|c>>2); return np.dstack([c,np.where(m,0,255)]).astype(np.uint8)
def bleed(im):                                                  # clear points take the colour beside them: no light border when it is drawn smaller
    c=im[...,:3].astype(float); k=im[...,3]>0
    for _ in range(6):
        s=np.zeros_like(c); n=np.zeros(k.shape)
        for y,x in((1,0),(-1,0),(0,1),(0,-1)): q=np.roll(k,(y,x),(0,1)); s+=np.roll(c,(y,x),(0,1))*q[...,None]; n+=q
        f=~k&(n>0); c[f]=s[f]/n[f][:,None]; k=k|f
    return np.dstack([c,im[...,3]]).astype(np.uint8)
def board(all_,cut=126):                                        # the game's own layout: eyes (3), mouths (4) and the whole one
    o=np.zeros((388,520,4),np.uint8); o[1:193,391:519]=all_
    for x in(1,131,261): o[1:1+cut,x:x+128]=all_[:cut]
    for x in(1,131,261,391): o[195+cut:387,x:x+128]=all_[cut:]
    return bleed(o)
def pictures():                                                 # (number, colour) -> 520 x 388
    r={}; P=Pac(G+'data/enhanced/0008.pac'); model=P.read('ffto/common/face/texture/wldface_134_08_uitx.tex')
    for i in NEW+HID:
        b=fill(fpk(V.NEWDRAW[i])[:512] if i in HID else new(i)); pal=np.frombuffer(b[:512],'<u2').reshape(16,16); a=upright(art(i)[1]); m=ground(a,pal[8])
        a4,m4=scale2(scale2(a)),scale2(scale2(m.astype(np.uint8)))>0
        for c in range(8,13): r[FNUM[i],c]=board(paint(a4,pal[c],m4))
    t=tex.load(model); old=np.frombuffer(A.read(next(f for i,f,*_ in drows(170) if i==134))[:512],'<u2').reshape(16,16)[8]; pn=np.frombuffer(new(151)[:512],'<u2').reshape(16,16)
    q=lambda p:(lambda v:np.stack([v&31,v>>5&31,v>>10&31],-1)*255/31)(p.astype(int)); O=q(old); x=t[...,:3].reshape(-1,3).astype(float); d=((x[:,None]-O[None])**2).sum(-1)
    k=np.argpartition(d,2,1)[:,:2]; w=1/(np.take_along_axis(d,k,1)+4)**1.5; w/=w.sum(1,keepdims=True)
    for c in(8,9,10): n=(q(pn[c])[k]*w[...,None]).sum(1).round().clip(0,255).astype(np.uint8).reshape(388,520,3); r[FNUM[151],c]=bleed(np.dstack([n,t[...,3]]))
    return r,model
def portraits():
    r,model=pictures(); P=Pac(G+'data/enhanced/0008.pac'); part=P.read('ffto/common/face/textureparts/wldface_134_08_uitx.utexpt'); o={}
    for (n,c),im in r.items():
        s=f'wldface_{n:03}_{c:02}_uitx'; o[f'ffto/common/face/texture/{s}.tex']=tex.save(model,im); o[f'ffto/common/face/textureparts/{s}.utexpt']=part.replace(b'wldface_134_08_uitx',s.encode())
    return o
def fnv(b):
    h=0x811c9dc5
    for c in b: h=(h*0x1000193&0xffffffff)^c
    return h
def make_pack(top,F,align=1):                                  # same shape as 0008.en.pac, whose files are not compressed either
    names=sorted(F); so=0x400+56*len(names); st=b''; at={}
    for n in names: at[n]=so+len(st); st+=n.encode()+b'\0'
    end=so+len(st); off=(end+align-1)//align*align; H=bytearray(end); body=b''; 
    for k,n in enumerate(names):
        d=F[n]; struct.pack_into('<IBBHQQQQIIII',H,0x400+56*k,len(d),0,0,0,len(d),off+len(body),0,at[n],fnv(n.encode()),zlib.crc32(d),0,0); body+=d+bytes(-len(d)%align)
    H[so:end]=pac.mask(st); struct.pack_into('<4sIIBBHQ',H,0,b'PACK',end,len(names),1,1,0,off+len(body)); H[0x18:0x118]=pac.mask(top.encode().ljust(256,b'\0')); struct.pack_into('<QQQ',H,0x118,0,so,len(st))
    return bytes(H).ljust(off,b'\0')+body
if __name__=='__main__':
    from PIL import Image
    p=Pac(G+'data/enhanced/0008.en.pac'); F={n:p.read(n) for n in p.e}; m=make_pack(p.dir,F); H=p.H; z=[k for k in range(min(len(H),len(m))) if H[k]!=m[k] and not(k>=0x400 and k<0x400+56*len(F) and (k-0x400)%56 in range(16,24))]
    print('pack igual al del juego salvo los lugares de los datos:',len(H),struct.unpack_from('<I',m,4)[0],'distintos',[hex(k) for k in z[:12]],H[0x118:0x130].hex(' ',8)); os_=sorted((v[4],v[3]) for v in p.e.values()); print('primeros datos',[hex(a) for a,_ in os_[:4]],[hex(b) for _,b in os_[:4]])
