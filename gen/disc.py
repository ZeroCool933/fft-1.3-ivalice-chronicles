"""Read files of a disc image. files: name -> (lba, size)."""
import paths
import os,struct
ORIGINAL=paths.DISC
ISO=os.environ.get("BASE") or ORIGINAL        # BASE = another disc to build on or compare with
class Disc:
    def __init__(s,p=ISO):
        s.f=open(p,'rb'); s.files={}
        pv=s.sec(16,2048)[156:190]; s._walk(*struct.unpack('<I4xI',pv[2:14]),'')
    def sec(s,l,n):
        o=bytearray()
        while len(o)<n: s.f.seek(l*2352+24); o+=s.f.read(2048); l+=1
        return bytes(o[:n])
    def _walk(s,l,n,p):
        b=s.sec(l,n)
        for q in range(0,n,2048):
            i=q
            while i<q+2048 and b[i]:
                r=b[i:i+b[i]]; i+=b[i]; nm=r[33:33+r[32]]
                if nm in(b'\0',b'\1'): continue
                nm=p+nm.decode().split(';')[0]; a,z=struct.unpack('<I4xI',r[2:14])
                if r[25]&2: s._walk(a,z,nm+'/')
                else: s.files[nm]=(a,z)
    def read(s,n): return s.sec(*s.files[n])
