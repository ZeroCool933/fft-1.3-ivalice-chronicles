# ivalice_texgen.py [-v]: names and help of 1.3 written with Classic's letters, words and layout.
# rule: 1.3 is the spec. A text 1.3 does not change keeps the remake's; a changed name or sentence comes from 1.3; the data lines of a
# changed help are written again the way Classic writes them; the list of jobs that can equip comes from the 1.3 job table.
import sys,re,collections
from ivalice_txnorm import *; import ivalice_nombres as N; from ivalice_equipo import Data,who,JOBS; from disc import Disc
P.update({0x59:'on',0x5a:'ea',0x5b:' S',0x5c:'ar',0x5d:'ni',0x5e:'gh',0x60:'ic',0xda76:"'",0xda70:' ',0xda68:' '})
A,B=Disc(),Disc('work/fft-1.3.bin'); DB=Data(B)
OUT={' ':b'\x88','\n':b'\xf8','.':b'\x78',',':b'\x8b',':':b'\x7a',"'":b'\x7d','(':b'\x74',')':b'\x75','-':b'\x77','+':b'\x76','!':b'\x7c','/':b'\x79','%':b'\xf9','"':b'\x7e',
     '{0}':b'\xe3\0','{4}':b'\xe3\4','{8}':b'\xe3\x08','{t1}':b'\xee\x2c','{t2}':b'\xee\x58','{t3}':b'\xee\x84','{t4}':b'\xee\xb0','\u2003':b'\xfa','{t6}':b'\xee\x6e','^':b'\xd1\x10','?':b'\x7b',**{c:bytes([i]) for i,c in BASE.items() if i<0x3e}}
def enc(s): return b''.join(OUT[t] for t in re.findall(r'\{\w+\}|.',s,re.S))
S={**SHOW,0x78:'.',0x7a:':',0x7d:"'",0x74:'(',0x75:')',0x77:'-',0x76:'+',0x7c:'!',0x7e:'"',0x79:'/',0xf9:'%',0x7b:'?',0xf8:'\n',0xfa:' ',0xe300:'{0}',0xe308:'{8}',0xe304:'{4}',0xd110:'^',0xee2c:'{t1}',0xee58:'{t2}',0xee84:'{t3}',0xeeb0:'{t4}',0xee6e:'{t6}',0xda68:' '}
cl=lambda b:txt(b,S)
def wrap(t,w=56):
    r=[];l=''
    for x in t.split():
        if l and len(l)+1+len(x)>w: r.append(l); l=x
        else: l=(l+' '+x).strip()
    return '\n'.join(r+[l]) if l or r else ''
HA,HB=[sections(d.read('EVENT/WLDHELP.LZW'),1)[0] for d in(A,B)]; HC=sections(classic('0043_event_wldhelp.lzw'),0)[0]; WC=sections(classic('0039_event_world.lzw'),0)[0]
# ---- names
SPELL={'habilidad':{83,80,37,221,245,175,177,178,179,248,249,250,253,255,317,328,337,338,339,341,377,502,503,45},'objeto':{42,45,249},'trabajo':{155,157,158,159},'grupo':set(range(176,300))}  # only spelling of PS1, or not names
def fold(s): return s.replace('é','e').strip()
def names(kind):
    o={}; cs=N.copies(kind)
    for i in range(N.SRC[kind][2]):
        if i in SPELL[kind]: continue
        got=[(fold(c[0][i]),fold(c[1][i])) for c in cs if i<len(c[0]) and i<len(c[1])]
        new=[y for x,y in got if y and x.lower()!=y.lower() and y.lower()!='none']
        if new: o[i]=new[0]
    return o
NAMES={k:names(k) for k in N.SRC}
NAMES['habilidad'].update({100:'Spin Fist',103:'Earth Slash',216:'Melt'})     # their remake names now belong to 1.3's new spells
CN={'trabajo':[cl(s) for s in WC[6]],'objeto':[cl(s) for s in WC[7]],'habilidad':[cl(s) for s in WC[14]],'grupo':[cl(s) for s in WC[22]]}
# ---- words of data lines: PS1 name -> the name shown in Classic
W={}
sa,sc=sections(A.read('EVENT/SAMPLE.LZW'),1)[0][17],sections(classic('0038_event_sample.lzw'),0)[0][17]
for x,y in zip(sa,sc):
    x,y=plain(x).strip(),cl(y).strip()
    if x and y and '<' not in x+y: W[x.lower()]=y
STATUS=dict(W)
la=sections(A.read('EVENT/WORLD.LZW'),1)[0]
for k,s in(('habilidad',14),):
    for i,x in enumerate(la[s]):
        x=fold(plain(x))
        if x and i<len(CN[k]): W.setdefault(x.lower(),NAMES[k].get(i,CN[k][i]))
for i,n in NAMES['habilidad'].items(): W[n.lower()]=n
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8',errors='replace')
    print('estados',STATUS); print({k:len(v) for k,v in NAMES.items()}); print('trabajo',NAMES['trabajo']); print('grupo',NAMES['grupo'])
    print('habilidad',NAMES['habilidad']); print('objeto',NAMES['objeto']); [enc(n) for v in NAMES.values() for n in v.values()]
