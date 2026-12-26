# spr.py : battle drawings. load(bytes) -> (16 palettes of 16 rgb555, 256x488 array of colour numbers); hd(entry) -> 976x512 array; view(index,pal) -> RGB
import struct,zlib,sys,numpy as np; import g2d
def nib(b): a=np.frombuffer(b,np.uint8); return np.stack([a&15,a>>4],1).reshape(-1)
def unrle(b,n):
    a=np.frombuffer(b,np.uint8); c=np.stack([a>>4,a&15],1).reshape(-1).tolist()+[0]*4; o=[]; j=0; L=len(c)-4
    while j<L and len(o)<n:
        v=c[j]; j+=1
        if v: o.append(v); continue
        if j>=L: break
        s=c[j]; j+=1
        if s==7: s=c[j]|c[j+1]<<4; j+=2
        elif s==8: s=c[j]|c[j+1]<<4|c[j+2]<<8; j+=3
        elif s==0: s=c[j]; j+=1
        o+=[0]*s
    o=(o+[0]*n)[:n]; q=np.array(o,np.uint8).reshape(-1,2)[:,::-1]; return q.reshape(-1)
def load(b):
    pal=np.frombuffer(b[:512],'<u2').reshape(16,16); a=nib(b[512:512+36864]).reshape(288,256)
    c=unrle(b[512+36864:],256*200).reshape(200,256); return pal,np.vstack([a,c])
def sheet(n):
    b=g2d.sheet(n); z,s=struct.unpack_from('<II',b,4); return zlib.decompress(b[16:]) if z&2 else b[16:16+s]
def hd(n): return (np.vstack([nib(sheet(n)).reshape(-1,512),nib(sheet(n+1)).reshape(-1,512)]))[:976]
def rgb(p): p=p.astype(int); return np.stack([(p&31)*8,(p>>5&31)*8,(p>>10&31)*8],-1).astype(np.uint8)
def view(ix,p,bg=(70,70,90)):
    q=rgb(p).copy(); im=q[ix]; im[ix==0]=bg; return im
