# ivalice_dib.py: battle drawings: PS1 table (disc place, size) -> Classic table (file number, size), and what 1.3 puts there
import sys,os,json,struct,collections; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from ivalice_gen import A,B,E,D
NUM={v:int(k) for k,v in json.load(open('gen/numeros.json')).items()}
inv=[{v[0]:k for k,v in d.files.items()} for d in(A,B)]; x,y,l=D['battle']; o=0x80094cd4-l
def rows(n=170):
    for i in range(n):
        p,q=struct.unpack_from('<II',x,o+8*i),struct.unpack_from('<II',y,o+8*i); yield i,inv[0].get(p[0]),p[1],inv[1].get(q[0]),q[1],p,q
TABLES=(0x617ed0,0x618420); FIRST=5000       # both language copies; numbers the loader serves itself
def changed():
    r=[]
    for i,f,s,g,t,p,q in rows(159):
        if i<1 or not g: continue
        n=B.read(g); a=A.read(f) if f else b''
        if a and n[:len(a)]==a and not any(n[len(a):]): continue
        m=len(n.rstrip(b'\0')); m=(m+0x7ff)//0x800*0x800; m=max(m,min(len(a),len(n))); r.append((i,f,len(a),g,m,n[:m]))
    return r
if __name__=='__main__':
    for i,f,k,g,m,n in changed(): print(i,f,hex(k),g,hex(m),'classic',[struct.unpack_from('<II',E,b+8*i) for b in TABLES][0],'LONGER' if m>k else '')
