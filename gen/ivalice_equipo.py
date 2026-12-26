# who can equip each item, written like Classic writes it, from the job table (not from text)
import sys,re; from disc import Disc
JOBS=['Squire','Chemist','Knight','Archer','Monk','White','Black','Time','Summoner','Thief','Orator','Mystic','Geo.','Dragoon','Samurai','Ninja','Arith.','Bard','Dancer']
class Data:
    def __init__(s,d):
        E=d.read('SCUS_942.21'); at=lambda a,n:E[a-0x8000f800:a-0x8000f800+n]
        s.job=[at(0x800610b8+48*i,48) for i in range(160)]; s.item=[at(0x80062eb8+12*i,12) for i in range(254)]
    def can(s,item):
        t=s.item[item][5]; return [bool(s.job[0x4a+j][9+t//8]&(0x80>>t%8)) for j in range(19)] if t<32 else None
def who(can,names=JOBS):                 # [(colour, name)...] in rows of 5
    return [[(0 if c else 4,n) for c,n in list(zip(can,names))[r:r+5]] for r in range(0,19,5)]
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8',errors='replace')
    from ivalice_txt import *; a,b=Data(Disc()),Data(Disc('work/fft-1.3.bin'))
    C=sections(classic('0043_event_wldhelp.lzw'),0)[0][13]; ok=bad=none=ch=0; NO=[]
    for i in range(1,254):
        t=txt(C[i]).replace('<78>','.'); p=re.split(r'(<e30[048]>)',t); col='?'; see={}
        for q in p:
            if q in('<e300>','<e304>','<e308>'): col=q[4]; continue
            for n in JOBS:
                if col in'04' and re.search(r'(^|\\n|>| )'+re.escape(n)+r'(?=$|\\n|<)',q): see[n]=col=='0'
        g=a.can(i)
        if len(see)<19: none+=1; NO.append((i,t[-70:])); continue
        if [see[n] for n in JOBS]==g: ok+=1
        else: bad+=1; print('distinto',i,txt(C[i])[:14],a.item[i][5],[n for n,x in zip(JOBS,g) if x!=see[n]])
        ch+=b.can(i)!=g
    print('iguales',ok,'distintos',bad,'sin lista',none,'; cambian en 1.3',ch); print(NO[::6])
