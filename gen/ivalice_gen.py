# ivalice_gen.py [-v]: 1.3 as data for the Classic program -> dist/fft13.dat
# rule: 1.3 is the spec, so every row becomes the 1.3 row. The remake keeps only: rows empty both in PS1 and 1.3 (its own additions)
# and the picture bytes of items (0 and 1).
import sys,os,struct; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
from disc import Disc; from pac import Pac,G
A,B=Disc(),Disc('work/fft-1.3.bin'); E=open(G+'FFT_classic.exe','rb').read()
F={'main':('SCUS_942.21',0x8000f800),'battle':('BATTLE.BIN',0x80067000),'attack':('EVENT/ATTACK.OUT',0)}
D={k:(A.read(f),B.read(f),l) for k,(f,l) in F.items()}
SEC=[(0x1000,0x400,0x4d4e00),(0x4d6000,0x4d5200,0x134600),(0x60b000,0x609800,0xf6400)]
rva=lambda o:next(v+o-f for v,f,n in SEC if f<=o<f+n)
J=[1]+[2]*4+[1]*39; 
# name, program, PS1 address, row, rows, classic file place, classic row, place of the added byte, sizes of the values in a row
T=[('trabajos','main',0x800610b8,48,160,0x611de9-9*49,49,13,[1,2,2,2,2]+[1]*39),
 ('habilidades: datos comunes','main',0x8005ebf0,8,512,0x613cd0,8,None,[2]+[1]*6),
 ('habilidades: accion','main',0x8005fbf0,14,368,0x6104c0,14,None,[1]*14),
 ('saltos','main',0x8006102c,2,12,0x613ca0,2,None,[1]*2),
 ('carga del arquero','main',0x80061044,2,8,0x613cc0,2,None,[1]*2),
 ('requisitos de trabajos','main',0x800660c4,10,19,0x536050,12,None,[1]*10),
 ('objetos','main',0x80062eb8,12,254,0x663040,12,None,[1]*8+[2]+[1]*2),
 ('armas','main',0x80063ab8,8,128,0x663c40,8,None,[1]*8),
 ('escudos y armaduras','main',0x80063eb8,2,112,0x664040,2,None,[1]*2),
 ('accesorios y consumibles','main',0x80063f98,1,44,0x664120,1,None,[1]),
 ('efectos de estado','main',0x80063fc4,6,128,0x664150,6,None,[1]*6),
 ('bonos de objetos','main',0x800642c4,25,80,0x664450,25,None,[1]*25),
 ('grupos de habilidades','main',0x80064a94,25,176,0x536350,25,None,[25]),
 ('habilidades de monstruos','main',0x80065bc4,5,48,0x536160,5,None,[5]),
 ('estados','main',0x80065de4,16,40,0x611950,16,None,[1]*16),
 ('objetos por cazar','main',0x80066064,2,48,0x6118e0,2,None,[1]*2),
 ('tesoros de los mapas','battle',0x800f5e74,4,512,0x615d23-(0x800f62d7-0x800f5e74),4,None,[1]*4),
 ('animaciones','battle',0x80093e10,3,454,0x539630,3,None,[1]*3),
 ('posturas de los dibujos','battle',0x80094748,4,159,0x539ba0,4,None,[1]*4),
 ('efectos visuales','battle',0x801b63f0,2,512,0x542952-2,2,None,[2])]
def rows(t):
    n,p,a,w,c,f,v,cut,sz=t; x,y,l=D[p]
    for i in range(c):
        z=E[f+v*i:f+v*i+v]; o=[k+(cut is not None and k>=cut) for k in range(w)]
        yield i,x[a-l+w*i:a-l+w*i+w],y[a-l+w*i:a-l+w*i+w],bytes(z[k] for k in o),[f+v*i+k for k in o]
def build():
    out=[]; rep=[]
    for t in T:
        n=t[0]; ch=own=kept=same=0
        for i,x,y,z,o in rows(t):
            same+=x==z; ch+=x!=y
            if n!='requisitos de trabajos' and not any(x) and not any(y): kept+=any(z); continue
            y=bytearray(y)
            if n=='objetos':
                for k in(0,1):
                    if x[k]==y[k]: y[k]=z[k]
            own+=x==y and z!=y
            out+=[(o[q],z[q],y[q]) for q in range(len(y)) if z[q]!=y[q]]
        rep.append((n,same,t[4],ch,own,kept))
    return out,rep
if __name__=='__main__':
    out,rep=build()
    for n,m,c,ch,own,kept in rep: print(f'{n:28} igual a PS1 {m}/{c}; filas del 1.3 {ch}, vueltas a PS1 {own}, propias del remake que quedan {kept}')
    import ivalice_dib as W
    files={224+k:B.read(f'BATTLE/ENTD{k+1}.ENT') for k in range(4)}
    for i,f,k,g,m,n in W.changed():
        files[W.FIRST+i]=n
        for t in W.TABLES:
            z=struct.pack('<II',W.FIRST+i,m); o=t+8*i; out+=[(o+q,E[o+q],z[q]) for q in range(8) if E[o+q]!=z[q]]
    files[W.NUM['BATTLE/HYOU2.SP2']]=B.read('BATTLE/88.SP2')      # the second sheet of the look 137
    import ivalice_texarch as X, zlib
    for f,(a,b,n) in X.build().items(): files[0x10000+X.NUM[f]]=struct.pack('<II',len(a),zlib.crc32(a))+b
    out.sort(); assert len({o for o,_,_ in out})==len(out),'two tables write the same place'; R=[]
    for o,a,b in out:
        r=rva(o)
        if R and r==R[-1][0]+len(R[-1][1]): R[-1][1].append(a); R[-1][2].append(b)
        else: R.append([r,bytearray([a]),bytearray([b])])
    import json
    for r,a,b in json.load(open('work/codigo.json')): R.append([r,bytes.fromhex(a),bytes.fromhex(b)])      # rules, from ivalice_codigo.py
    os.makedirs('ivalice',exist_ok=True); ts=struct.unpack_from('<I',E,struct.unpack_from('<I',E,0x3c)[0]+8)[0]
    with open('dist/fft13.dat','wb') as f:        # all little endian: head, edits (place, length, old, new), files (number, length, data)
        f.write(b'FT13'+struct.pack('<III',ts,len(R),len(files)))
        for r,a,b in R: f.write(struct.pack('<IH',r,len(a))+a+b)
        for n,d in sorted(files.items()): f.write(struct.pack('<II',n,len(d))+d)
    print(len(out),'bytes,',len(R),'cambios,',len(files),'archivos -> dist/fft13.dat')
