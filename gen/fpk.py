# fpk.py: a file of the remake's numbered pack (system/ffto/fftpack.bin): fpk(n) -> bytes. The big file is unpacked once to work/fftpack.bin (not a game file)
import sys,os,struct; from pac import Pac,G
C='work/fftpack.bin'; _f=None
def fpk(n):
    global _f,_o,_s
    if _f is None:
        if not os.path.exists(C): open(C,'wb').write(Pac(G+'data/enhanced/0007.en.pac').read('ffto/fftpack.bin'))
        _f=open(C,'rb'); N=struct.unpack('<I',_f.read(4))[0]; _f.seek(16); _o=struct.unpack(f'<{N}I',_f.read(4*N)); _s=struct.unpack(f'<{N}I',_f.read(4*N))
    _f.seek(_o[n]); return _f.read(_s[n])
