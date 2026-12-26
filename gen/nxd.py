# nxd.py: the remake's small data tables (*.nxd), layout read from the files' own bytes. rows(d) -> [(keys, place, size)]
import struct
def u(d,o,n=1): r=struct.unpack_from(f'<{n}I',d,o); return r[0] if n==1 else r
def rows(d):
    assert d[:4]==b'NXDF'; kind,two=d[8],d[9]; r=[]
    if two in(1,2):
        base,n=u(d,0x20),u(d,0x24)
        for i in range(n): k,o=u(d,base+8*i,2); r.append(((k,),base+8*i+o))
    else:
        g,n=0x20+u(d,0x20),u(d,0x24)
        for i in range(n):
            k,o,c=u(d,g+12*i,3)
            for j in range(c): p=g+12*i+o+12*j; a,b,q=u(d,p,3); r.append(((a,b),p+q))
    s=sorted(x[1] for x in r); return r,(s[1]-s[0] if len(s)>1 else 0)
