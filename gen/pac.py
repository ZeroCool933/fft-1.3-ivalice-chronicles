# pac.py PACK [filter] [OUTDIR]: list or extract the remake's data packs. Layout read from the files' own bytes;
# compressed blocks go through Microsoft's DirectStorage library that ships with the game (CPU codec).
import paths
import sys,os,struct,ctypes,zlib
G=paths.GAME
K=bytes.fromhex('e612d6549a8f4c53'); 
def mask(b):                      # in steps of 8, 4, 2 and 1 bytes; every step starts the pattern again
    o=bytearray(b); p=0
    for w in(8,4,2,1):
        while len(b)-p>=w:
            for i in range(w): o[p+i]^=K[i]
            p+=w
    return bytes(o)
_c=None
def inflate(src,n):
    global _c
    if _c is None:
        os.add_dll_directory(G); ctypes.WinDLL(G+'dstoragecore.dll'); d=ctypes.WinDLL(G+'dstorage.dll'); p=ctypes.c_void_p()
        iid=(ctypes.c_char*16).from_buffer_copy(struct.pack('<IHH',0x84ef5121,0x9b43,0x4d03)+bytes.fromhex('b5c1cc34606b262d'))
        r=d.DStorageCreateCompressionCodec(1,1,iid,ctypes.byref(p)); assert r==0,hex(r&0xffffffff)
        vt=ctypes.cast(ctypes.cast(p,ctypes.POINTER(ctypes.c_void_p))[0],ctypes.POINTER(ctypes.c_void_p))
        f=ctypes.WINFUNCTYPE(ctypes.c_long,ctypes.c_void_p,ctypes.c_void_p,ctypes.c_size_t,ctypes.c_void_p,ctypes.c_size_t,ctypes.POINTER(ctypes.c_size_t))(vt[4]); _c=(p,f)
    out=ctypes.create_string_buffer(n); got=ctypes.c_size_t(); r=_c[1](_c[0],src,len(src),out,n,ctypes.byref(got)); assert r==0 and got.value==n,(hex(r&0xffffffff),got.value,n)
    return out.raw
class Pac:
    def __init__(s,path):
        s.f=open(path,'rb'); h=s.f.read(0x400); size,n=struct.unpack_from('<II',h,4); s.f.seek(0); H=s.f.read(size); s.H=H; enc=H[13]
        s.dir=(mask(H[0x18:0x118]) if enc else H[0x18:0x118]).split(b'\0')[0].decode(); so,sl=struct.unpack_from('<QQ',H,0x120)
        names=mask(H[so:so+sl]) if enc else H[so:so+sl]; s.e={}; s.cache={}
        for i in range(n):
            cs,comp,kind,_,ds,off,ch,no,hsh,crc,_,_=struct.unpack_from('<IBBHQQQQIIII',H,0x400+56*i)
            s.e[names[no-so:names.index(b'\0',no-so)].decode()]=(cs,comp,kind,ds,off,ch,crc)
    def rd(s,o,n): s.f.seek(o); return s.f.read(n)
    def read(s,name):
        cs,comp,kind,ds,off,ch,crc=s.e[name]
        if not comp: d=s.rd(off,ds)
        elif kind==1: d=inflate(s.rd(off,cs),ds)
        elif kind==3:
            if ch not in s.cache: o,c,n=struct.unpack_from('<QII',s.H,ch); s.cache={ch:inflate(s.rd(o,c),n)}
            d=s.cache[ch][off:off+ds]
        else:
            k,_=struct.unpack('<II',s.rd(ch,8)); t=list(struct.unpack(f'<{k}I',s.rd(ch+8,4*k)))+[cs]; d=b''; left=ds
            for i in range(k): m=min(left,0x80000); d+=inflate(s.rd(off+t[i],t[i+1]-t[i]),m); left-=m
        assert zlib.crc32(d)==crc,(name,'checksum'); return d
if __name__=='__main__':
    p=Pac(G+'data/'+sys.argv[1]); w=sys.argv[2] if len(sys.argv)>2 else ''; o=sys.argv[3] if len(sys.argv)>3 else None
    L=[n for n in p.e if w in n]; print(p.dir,len(p.e),'files,',len(L),'chosen')
    for n in L[:40] if not o else L:
        if o: q=os.path.join(o,p.dir,n); os.makedirs(os.path.dirname(q),exist_ok=True); open(q,'wb').write(p.read(n))
        else: print(' ',p.e[n][3],n)
