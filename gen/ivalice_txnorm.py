# plain, comparable words of PS1 texts (original and 1.3): punctuation, double letters, line breaks and spaces made equal
import sys,re,collections; from ivalice_txt import *
P={0xfa:' ',0xf8:'\n',0x5f:'.',0xd9b6:'.',0x46:':',0xd9bd:':',0x56:'  ',0x57:'e ',0x58:'r ',0x93:"'",0xd9c1:"'",0xda74:',',0xd9bc:', ',0x8b:', ',0xd11d:'-',0xd9b8:'%',0xda73:' ',0xd11e:'+',0x42:'+',
   0xd9c0:'"',0x91:'"',0x8d:'(',0x8e:')',0xd9be:'(',0xd9bf:')',0xd11a:'!',0x3e:'!',0x40:'?',0xd9c4:'?',0x44:'/',0xd9c6:'/',0xd9c9:'?',0xda77:'"',0xe300:'{0}',0xe308:'{8}',0xe304:'{4}',0xe3f0:'{4}',0xd110:'^',0xb2:'-',0xff:'|'}
P={**{i:c for i,c in BASE.items() if i<0x3e},**P}
def plain(b,ex={}): return ''.join(c if len(c)<3 or c[0]=='{' else c for c in [t for t in _p2(b,ex)])
def _p2(b,ex):
    i=0
    while i<len(b):
        n=arg(b,i); k=b[i] if n==1 else b[i]<<8|(b[i+1] if i+1<len(b) else 0); yield P.get(k) or ex.get(k) or f'<{k:x}>'; i+=n
def flat(t): return re.sub(r'\s+',' ',re.sub(r'\{\d\}|\^|\bCalc\b|\n',' ',t)).strip(' .').replace(' .','.')
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8',errors='replace')
    from disc import Disc; a,b=Disc(),Disc('work/fft-1.3.bin'); show=sys.argv[1:]
    for f,ks in {'EVENT/WORLD.LZW':(6,7,14,15,16,18,21,22,23,24,26,27,28,29),'EVENT/WLDHELP.LZW':(1,2,4,12,13,15,16,17,19,20),'EVENT/HELP.LZW':(2,11,20),'EVENT/ATCHELP.LZW':(11,12,13,15,19)}.items():
        A,B=sections(a.read(f),1)[0],sections(b.read(f),1)[0]
        for k in ks:
            d=[(i,flat(plain(x)),flat(plain(y))) for i,(x,y) in enumerate(zip(A[k],B[k])) if flat(plain(x)).lower()!=flat(plain(y)).lower()]
            u=collections.Counter(re.findall(r'<\w+>',' '.join(y for _,_,y in d)))
            print(f[6:],k,'de verdad cambian',len(d),'signos sin nombre',dict(u.most_common(8)))
            if f'{f[6:].split(".")[0]}{k}' in show:
                for i,x,y in d: print('  ',i,'|',x[:260],'\n      ->',y[:260])
