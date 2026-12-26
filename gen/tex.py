# tex.py: the remake's portrait textures (read from their own bytes). load(bytes) -> RGBA array; save(model bytes, RGBA) -> bytes with the same header
import struct,ctypes,io,zlib,sys,numpy as np; import pac
from PIL import Image
def raw(d): off,cz,n=struct.unpack_from('<III',d,0x48); return pac.inflate(d[off:off+(cz>>2)],n) if cz&1 else d[off:off+n]
def dds(b,w,h):
    H=struct.pack('<4s7I44x',b'DDS ',124,0x81007,h,w,len(b),0,1)+struct.pack('<2I4s5I',32,4,b'DX10',0,0,0,0,0)+struct.pack('<5I',0x1000,0,0,0,0)+struct.pack('<5I',98,3,0,1,0)
    return np.array(Image.open(io.BytesIO(H+b)).convert('RGBA'))
def size(d): return struct.unpack_from('<HH',d,0x32)
def load(d):
    w,h=size(d); b=raw(d); r=w//4*16; p=(r+255)//256*256; return dds(b''.join(b[p*y:p*y+r] for y in range(h//4)),w,h)
def deflate(b):                                                 # DirectStorage's own CPU codec, as the game's files use
    pac.inflate.__globals__['_c'] or pac.Pac(pac.G+'data/enhanced/0010.pac').read(next(iter(pac.Pac(pac.G+'data/enhanced/0010.pac').e)))
    p,_=pac._c; vt=ctypes.cast(ctypes.cast(p,ctypes.POINTER(ctypes.c_void_p))[0],ctypes.POINTER(ctypes.c_void_p))
    F=ctypes.WINFUNCTYPE(ctypes.c_long,ctypes.c_void_p,ctypes.c_void_p,ctypes.c_size_t,ctypes.c_int,ctypes.c_void_p,ctypes.c_size_t,ctypes.POINTER(ctypes.c_size_t))(vt[3])
    m=len(b)*2+65536; o=ctypes.create_string_buffer(m); g=ctypes.c_size_t(); r=F(p,b,len(b),1,o,m,ctypes.byref(g)); assert r==0,hex(r&0xffffffff); return o.raw[:g.value]
W4=np.array([0,4,9,13,17,21,26,30,34,38,43,47,51,55,60,64])
def bc7(im):                                                    # mode 6 only: one line of colour with alpha per block, 16 steps
    h,w,_=im.shape; X=im.reshape(h//4,4,w//4,4,4).transpose(0,2,1,3,4).reshape(-1,16,4).astype(float); m=X.mean(1,keepdims=True); Y=X-m
    C=np.einsum('bij,bik->bjk',Y,Y)+np.eye(4)*1e-6; v=np.linalg.eigh(C)[1][:,:,-1]; t=np.einsum('bij,bj->bi',Y,v); best=None
    a=m[:,0]+v*t.min(1)[:,None]; b=m[:,0]+v*t.max(1)[:,None]
    for it in range(3):
        for pa in(0,1):
            for pb in(0,1):
                qa=np.clip(np.round((a-pa)/2),0,127).astype(int); qb=np.clip(np.round((b-pb)/2),0,127).astype(int); A=qa*2+pa; Bc=qb*2+pb
                P=((64-W4)[None,:,None]*A[:,None]+W4[None,:,None]*Bc[:,None]+32)>>6; e=((X[:,:,None]-P[:,None])**2).sum(-1); ix=e.argmin(-1); s=e.min(-1).sum(-1)
                n=(s,qa,qb,np.full(len(s),pa),np.full(len(s),pb),ix)
                if best is None: best=[x.copy() for x in n]
                else: k=s<best[0]; [x.__setitem__(k,y[k]) for x,y in zip(best,n)]
        w1=W4[best[5]]/64.; w0=1-w1; aa,bb,ab=(w0*w0).sum(1),(w1*w1).sum(1),(w0*w1).sum(1); d=aa*bb-ab*ab; ok=d>1e-9; d=np.where(ok,d,1)
        p,q=np.einsum('bi,bij->bj',w0,X),np.einsum('bi,bij->bj',w1,X); a=np.where(ok[:,None],(p*bb[:,None]-q*ab[:,None])/d[:,None],a); b=np.where(ok[:,None],(q*aa[:,None]-p*ab[:,None])/d[:,None],b)
    s,qa,qb,pa,pb,ix=best; f=ix[:,0]>7; qa[f],qb[f]=qb[f],qa[f].copy(); pa[f],pb[f]=pb[f],pa[f].copy(); ix[f]=15-ix[f]; out=bytearray()
    for i in range(len(s)):
        v=1<<6; o=7
        for c in range(4):
            v|=int(qa[i,c])<<o; o+=7; v|=int(qb[i,c])<<o; o+=7
        v|=int(pa[i])<<o; o+=1; v|=int(pb[i])<<o; o+=1; v|=int(ix[i,0])<<o; o+=3
        for k in range(1,16): v|=int(ix[i,k])<<o; o+=4
        assert o==128; out+=v.to_bytes(16,'little')
    return bytes(out)
def save(model,im):
    w,h=size(model); assert im.shape==(h,w,4); b=bc7(im); r=w//4*16; p=(r+255)//256*256; b=b''.join(b[r*y:r*y+r].ljust(p,b'\0') for y in range(h//4))[:p*(h//4-1)+r]
    n=struct.unpack_from('<I',model,0x50)[0]; assert len(b)==n,(len(b),n); z=deflate(b); H=bytearray(model[:0x60]); struct.pack_into('<I',H,0x3c,len(z)); struct.pack_into('<I',H,0x40,zlib.crc32(z)); struct.pack_into('<I',H,0x4c,len(z)<<2|1); return bytes(H)+z
