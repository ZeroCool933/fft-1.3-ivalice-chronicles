# texto.py: names of the game (plain sections of WORLD.BIN) in the original and in a modded disc; learns the double letters of the mod
import sys,os,re,struct,collections; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
BASE={i:c for i,c in enumerate('0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz')}
BASE.update({0xfa:' ',0x3e:'!',0x40:'?',0x42:'+',0x44:'/',0x46:':',0x5f:'.',0xb2:'-',0x8d:'(',0x8e:')',0x91:'"',0x93:"'",0x95:' '})
def raw(w,at,count=600):
    s=w[at-0x800e0000:]; out=[]; cur=[]; i=0
    while len(out)<count and i<len(s):
        c=s[i]; i+=1
        if c==0xfe: out.append(tuple(cur)); cur=[]
        elif 0xd0<=c<=0xdf: cur.append(c<<8|s[i]); i+=1
        else: cur.append(c)
    return out
def learn(pairs):
    v=collections.defaultdict(collections.Counter)
    for a,b in pairs:
        t=''.join(BASE.get(c,'~') for c in a); u=[c for c in b if c not in BASE]
        if not u or '~' in t: continue
        m=re.fullmatch(''.join(re.escape(BASE[c]) if c in BASE else '(.{1,3}?)' for c in b),t)
        if m:
            for c,g in zip(u,m.groups()): v[c][g]+=1
    return {c:x.most_common(1)[0][0] for c,x in v.items()}, v
def txt(t,extra={}): return ''.join(BASE.get(c) or extra.get(c) or f'<{c:x}>' for c in t)
SECT=0x8014e5c0
def section(w,k): return SECT+struct.unpack_from('<I',w,SECT-0x800e0000+4*k)[0]+0
def load(a,b):
    A,B=a.read('WORLD/WORLD.BIN'),b.read('WORLD/WORLD.BIN'); r={}; pairs=[]
    for n,at,c in(('skill',0x8018e4e8,256),('job',0x8018e938,160),('ability',0x8018eebc,512)): r[n]=(raw(A,at,c),raw(B,at,c)); pairs+=zip(*r[n])
    return r,pairs,A,B
if __name__=='__main__':
    from disc import Disc
    a,b=Disc(),Disc(sys.argv[1]); r,pairs,A,B=load(a,b); ex,v=learn(pairs)
    print({hex(k):(x,sum(v[k].values()),len(v[k])) for k,x in ex.items()})
    for n in r: print(n,[f'{i}:{txt(q,ex)}' for i,q in enumerate(r[n][1]) if '<' in txt(q,ex)][:25])
    off=struct.unpack_from('<32I',A,SECT-0x800e0000); print([hex(o) for o in off])
    dag=bytes([0x0d,0x24,0x2a,0x2a,0x28,0x35,0xfe]); i=-1
    while (i:=A.find(dag,i+1))>=0: print('Dagger at',hex(0x800e0000+i),A[i-20:i].hex())
