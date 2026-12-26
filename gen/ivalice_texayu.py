# ivalice_texayu.py [KIND ROW...]: help texts of 1.3 in Classic's layout. Uses ivalice_texgen (names, words).
import sys,re,collections; from ivalice_texgen import *
E8=B.read('SCUS_942.21'); L8=0x8000f800
EL={'fire':'Fire','lightning':'Lightning','lightening':'Lightning','ice':'Ice','wind':'Wind','earth':'Earth','water':'Water','holy':'Holy','dark':'Dark','darkness':'Dark'}
ELW='|'.join(EL)
LAB={'attack power':'Attack: ','evade':'Block: ','range':'Range: ','effect':'Radius: ','vert':'Vert','vertical':'Vert','mp':'MP','sp':'Speed','speed':'Speed ','add':'Effect: ','adds':'Effect: ','cancel':'Immune: ','always':'Permanent: ','initial':'Battle Start: ',
     'strengthen':'Boosts: ','half':'Halves: ','absorb':'Absorbs: ','weak':'Weakness: ','magic':'Spell Effect: ','ability':'Ability: ','at':'ATK ','ma':'ATK2','pa':'ATK1','hp':'HP ','move':'Move ','jump':'Jump ','s, ev':'S-EV ','a, ev':'A-EV ',
     'trigger':'Trigger: ','ground type':'Terrain: ','all stats':'All Stats ','absorb and strengthen':'Absorbs, Boosts: '}
ISEL={'Boosts: ','Halves: ','Absorbs: ','Weakness: ','Absorbs, Boosts: '}
MISS=collections.Counter(); KEYS=sorted(W,key=len,reverse=True)
EXTRA={'doubleshot':'Doubleshot','double blow':'Double Blow','decapitate':'Decapitate','deadly strike':'Deadly Strike','diminish':'Diminish','bio3':'Bio 3','positive status':'Good Status','negative status':'Bad Status','negative statuses':'Bad Status',
 'all negative status':'All Bad Status','all positive status':'All Good Status','randon negative status':'Random Bad Status','random negative status':'Random Bad Status','most status effects':'Most Status Effects','cancel charging':'Cancels Charging','invite':'Traitor','defend':'Defending'}
def words(v,el=False):                     # list of statuses / spells / elements in Classic's words
    v=v.replace(' - ',', ').strip(' ,.'); o=[]
    for x in re.split(r'\s*,\s*|\s{2,}',v):
        x=x.strip(' .:')
        if not x: continue
        k=x.lower()
        if el and all(q in EL for q in k.split()): o+=[EL[q] for q in k.split()]; continue
        r=W.get(k)
        if r is None and k in EXTRA: r=EXTRA[k]
        if r is None:                      # names one after the other without commas
            q=k; got=[]
            while q:
                n=next((n for n in KEYS if q.startswith(n) and (len(q)==len(n) or q[len(n)]==' ')),None)
                if n is None: break
                got.append(W[n]); q=q[len(n):].strip()
            if got and not q: r=', '.join(got)
        if r is None and ' or ' in k: r=' or '.join(W.get(q,q.title()) for q in k.split(' or '))
        if r is None: MISS[x]+=1; r=x
        o.append(r)
    return ', '.join(o)
def cut(b):                                # plain text of 1.3 / PS1 -> (sentence, data)
    t=plain(b).replace('{0}:',':{0}').replace('::',':'); t=re.sub(r'\{8\}\s*[^{}\n]*?:?\s*\{[04]\}[: ]*(\{[04]\})?\s*(Sq|Ch)\b[\s\S]*$','',t)
    m=re.search(r'\{8\}|\b(?:%s) +elemental|HP restore|MP restore'%ELW,t,re.I)
    # the data starts at the first label or element that begins a line (or at the first label)
    if not m: return t,''
    a=m.start(); return t[:a],t[a:]
def data(t,item):                          # data lines of 1.3 -> [(label,value)...] in Classic's words
    t=re.sub(r'\{4\}','{0}',t); r=[]; ex=[]
    def el(m): r.append(('Element: ',EL[m[1].lower()])); return ' '
    t=re.sub(r'(HP|MP) restore\.?\s*(\d*)',lambda m:'{8}@rest{0}'+(m[2]+' ' if m[2] else '')+m[1]+'{0}',t); t=t.replace('Dark Element ','Dark elemental ')
    t2=re.sub(r'\b(%s)\s+elemental\.?'%ELW,lambda m:'{8}@elem{0}'+EL[m[1].lower()]+'{0}',t,flags=re.I)
    for m in re.finditer(r'\{8\}([^{}]*)\{0\}([^{}]*)|([^{}]+)|\{\d\}',t2):
        if m[1] is None:
            if m[3] and m[3].strip(' .\n'): r.append(('',re.sub(r'\s+',' ',m[3]).strip()))
            continue
        k=re.sub(r'\s+',' ',m[1]).strip(' :.').lower(); v=re.sub(r'\s+',' ',m[2]).strip(' :')
        if k=='@elem': r.append(('Element: ',v.strip())); continue
        if k=='@rest': r.append(('Restores: ',v.strip())); continue
        if k.startswith('women'): continue
        if k not in LAB: MISS['label '+k]+=1; r.append((m[1].strip()+' ',v)); continue
        n=LAB[k]
        if item:
            if n=='MP': n='MP '
            if n=='Attack: ' or n=='Block: ' or n=='Range: ' or n=='Attack: ':
                x=re.match(r'\s*(\d+%?)\s*(.*)$',v); 
                if x: r.append((n,x[1])); v=x[2]
                tail=[]
                if '2-swords' in v or re.search(r'\d-swords',v): tail.append('Dual Wield')
                if re.search(r'2 hands only',v): tail.append('2H')
                elif re.search(r'2 hands',v): tail.append('1H / 2H')
                if tail: r[-1]=(r[-1][0],r[-1][1]+' '+' '.join(tail))
                v=re.sub(r'\d-swords|2 hands only|2 hands','',v).strip()
                if v: r.append(('',v))
                continue
            if n in('S-EV ','A-EV '): r.append((n,re.sub(r'Physical\s*(\d+%)','(Phys.) \\1',re.sub(r'Magic\s*(\d+%)','(Mag.) \\1',v)))); continue
            if n in('ATK ','ATK1','ATK2'): r.append(('ATK ',{'ATK1':'(Phys.) ','ATK2':'(Mag.) '}.get(n,'')+re.sub(r'Physical ?','(Phys.) ',re.sub(r'Magic ?','(Mag.) ',re.sub(r'(?<![+\d])(\d+)','+\\1',v))))); continue
            if n[-1]==' ' and ':' not in n: r.append((n,('+' if v[:1].isdigit() else '')+v)); continue
            h=re.search(r'2 hands( only)?',v)
            if h: v=v.replace(h[0],'').strip()
            r.append((n,words(v,n in ISEL)))
            if h: r.append(('','2H' if h[1] else '1H / 2H'))
            continue
        # abilities
        if n=='Vert': 
            r[-1]=(r[-1][0],r[-1][1]+', Vert. '+v); continue
        if n in('Range: ','Radius: '):
            up='^' in v; v=v.replace('^','').replace('Calc','').strip()
            v=re.sub(r',?\s*(Vertical|V:)\s*(\d+)',', Vert. \\2',v); v=re.sub(r'(\d)v(\d)','\\1, Vert. \\2',v)
            v=re.sub(r'\b(all )(allies|enemies)\b',lambda m:'All '+m[2].title(),v,flags=re.I); v=v.replace('(4 directions)','(4-dir.)').replace('(8 directions)','(8-dir.)').replace('4 directions','4-dir.').replace('4 Directions','4-dir.')
            v=re.sub(r'^Auto$','Self',v); v=re.sub(r'^Weapon$',"Weapon's",v); v=re.sub(r'\bdepends on weapon\b',"Weapon's",v)
            v=re.sub(r' (enemy|ally)$',lambda m:' (Enemies)' if m[1]=='enemy' else ' (Allies)',v)
            r.append((n,v)); 
            if up: r.append(('','^'))
        elif n in('MP','Speed'):
            up='^' in v; v=v.replace('^','').replace('Calc','').strip(); r.append((n+': ',v)); 
            if up: r.append(('','^'))
        elif n=='Immune: ': r.append(('Removes: ',words(v)))
        elif n=='Effect: ': r.append((n,words(v)))
        elif n=='Trigger: ': r.append((n,{'hp damage':'HP Loss','physical attack':'Physical Attack','physical attacks':'Physical Attack','throw':'Throw','critical':'Critical','magic':'Magick','arrow':'Arrow'}.get(v.strip(' .').lower(),v.strip(' .'))))
        else: r.append((n,v))
    return r
WIDE='\u2003'                            # the remake's wide space between data (code fa)
def lay(d,w=59):                           # data -> lines, breaking before a label
    m=[]
    for k,v in d:                          # the same label twice in a row is one list
        if m and k and m[-1][0]==k and k.endswith(': '): m[-1]=(k,m[-1][1]+', '+v)
        else: m.append((k,v))
    d=m
    m=[]
    for k,v in d:                          # 'Dual Wield' and the hands are data of their own
        q=re.split(r'(?<=%) (?=Dual|[12]H)|(?<=Dual Wield) (?=1H)',v); m+=[(k,q[0])]+[('',x) for x in q[1:]]
    d=m; L=['']; ln=0
    for n0,(k,v) in enumerate(d):
        s=f'{{8}}{k}{{0}}{v}' if k else v; n=len(k+v)
        g=WIDE if k or v.startswith(('Dual Wield','1H','2H')) else ' '; q0=3 if g==WIDE else 1
        if ln and (ln+q0+n>w) and v!='^':
            L.append(''); ln=0
        if n>w and k:                     # long list: break inside
            q=wrap(k+v,w).split('\n'); q[0]=f'{{8}}{k}{{0}}'+q[0][len(k):]; L[-1]+=q[0]; L+=q[1:]; ln=len(q[-1]); continue
        L[-1]+=(g if ln else '')+s; ln+=n+(q0 if ln else 0)
    return '\n'.join(L)
def wholist(i,c):
    g=DB.can(i)
    if g is None or 'Dancer' not in c: return ''
    t='';col=None
    for r,row in enumerate(who(g)):
        t+='\n' if r else ''
        for q,(k,n) in enumerate(row):
            if q: t+='{t%d}'%q
            if k!=col: t+='{%d}'%k; col=k
            t+=n
    return t

def tabrows(d):
    E=d.read('SCUS_942.21'); at=lambda a,n:E[a-L8:a-L8+n]
    return [at(0x80062eb8+12*i,12) for i in range(254)],[at(0x80063ab8+8*i,8) for i in range(128)],[at(0x80063eb8+2*i,2) for i in range(112)],[at(0x800642c4+25*i,25) for i in range(80)]
TB=tabrows(B)
def fix(d,i):                              # numbers of an item come from the 1.3 tables, not from its text
    it,wp,ar,bo=TB; b=bo[it[i][7]] if it[i][7]<80 else bytes(25); o=[]
    for k,v in d:
        if k in('ATK ','Speed ','Speed','Move ','Jump ','All Stats ','HP ','MP ','S-EV '): continue
        if k=='Spell Effect: ' and v.strip().isdigit() or not k and re.fullmatch(r'MA:?|\+\d+',v): continue
        if k=='Attack: ': v=re.sub(r'^\d+',str(wp[i][4]),v)
        if k=='Block: ' and i<128: v=re.sub(r'^\d+',str(wp[i][5]),v)
        o.append((k,v))
    x=[]
    if 128<=i<144: x.append(('S-EV ','(Phys.) %d%%'%ar[i-128][0]+(', (Mag.) %d%%'%ar[i-128][1] if ar[i-128][1] else '')))
    if 144<=i<208: x+=[(n,'+%d'%v) for n,v in zip(('HP ','MP '),ar[i-128]) if v]
    if b[0] or b[1]: x.append(('ATK ',', '.join('(%s) +%d'%(n,v) for n,v in(('Phys.',b[0]),('Mag.',b[1])) if v)))
    x+=[(n,'+%d'%v) for n,v in(('Speed ',b[2]),('Move ',b[3]),('Jump ',b[4])) if v]
    j=max([n+1 for n,(k,v) in enumerate(o) if k in('Attack: ','Block: ','Range: ','A-EV ')] or [0])
    return o[:j]+x+o[j:]
def sentC(c,item):                         # the remake's own sentence: from the heading to the first data line
    L=c.split('\n'); o=[]
    for j,l in enumerate(L):
        if l.startswith(('{8}','{0}','{4}','^')) and not(j==0 and item): break
        o.append(l)
    while o and not o[-1].strip(): o.pop()
    return '\n'.join(o)
FEM="women"
def helptext(k,i,HX=None):                 # one row of items (13) or abilities (15); None = keep the remake's
    item=k==13; HX=HX or HB; ra,rb,c=HA[k][i],HB[k][i],cl(HC[k][i]) if i<len(HC[k]) else ''
    same=flat(plain(ra)).lower()==flat(plain(rb)).lower(); li=wholist(i,c) if item and i<254 else ''
    if same and not(item and li and DA.can(i)!=DB.can(i)): return None
    if not plain(rb).strip(): return None
    a,b=cut(ra),cut(rb); sent=None
    if a[0].strip() and flat(a[0]).lower()==flat(b[0]).lower(): sent=sentC(c,item)
    else:
        j=next((j for j,x in enumerate(HA[k]) if len(flat(cut(x)[0]))>12 and flat(cut(x)[0]).lower()==flat(b[0]).lower()),None)
        sent=sentC(cl(HC[k][j]),item) if j is not None else None
        if sent is None: sent=wrap(b[0]) if not item else (c.split('\n')[0]+'\n' if c.startswith('{8}') else '')+wrap(b[0])
    if flat(a[1]).lower()==flat(b[1]).lower() and c and not item:      # only the sentence is new
        o=sentC(c,0); return sent+c[len(o):]
    d=data(b[1],item)
    if item and i<240: d=fix(d,i)
    if item and 'Females Only' in c and not li: d.append(('','Females Only'))
    t=sent+'\n'+lay(d) if d else sent
    if li: t+='\n'*(1+-len(t.split('\n'))%4)+li       # the list starts a page (4 lines), as in the remake
    return t.strip('\n')
TR={'counter ability':'Counter','counter abilities':'Counter','counter':'Counter','fly':'Fly','float':'Levitate','ignore height':'Ignore Elevation','move under water':'Move Underwater','move on water':'Waterwalking','move in water':'Swim','short charge':'Swiftness','teleport':'Teleport','defense up':'Defense Boost','magic defense up':'Magick Def. Boost'}
for x in('counter throw','critical quick','meatbone slash','counter flood','hp restore','blade grasp','counter magic','hamedo','damage split','regenerator','mp switch','dragon spirit','monster skill','two swords','two hands','maintenance','equip change'): TR[x]=W[x]
RE=re.compile(r"\s*(?:(innate:)|(cannot enter water)|((?:%s)(?:(?: and)? (?:%s))*) (absorb|cancel|half|weakness)\b|(absorbs?|halves) (every element|(?:%s)(?: and (?:%s))*)|(%s)(?![a-z]))[,.]?"%(ELW,ELW,ELW,ELW,'|'.join(sorted(TR,key=len,reverse=True))),re.I)
def traits(t):
    ab=[];r={};no=0;p=0;t=re.sub(r'\s+',' ',t).strip()
    while p<len(t):
        m=RE.match(t,p)
        if not m: return None
        if m[2]: no=1
        elif m[4]: r.setdefault({'absorb':'Absorbs','cancel':'Negates','half':'Halves','weakness':'Weakness'}[m[4].lower()],[]).extend(EL[x] for x in re.findall(ELW,m[3].lower()))
        elif m[5]: r.setdefault('Halves' if m[5][0] in'hH' else 'Absorbs',[]).extend(['All Elements'] if 'every' in m[6].lower() else [EL[x] for x in re.findall(ELW,m[6].lower())])
        elif m[7]: ab.append(TR[m[7].lower()])
        p=m.end()
    d=[('Ability: ' if len(ab)==1 else 'Abilities: ',', '.join(ab))] if ab else []
    d+=[(n+': ',', '.join(v)) for n,v in r.items()]
    return lay(d)+('\nCannot enter water.' if no else '')
def jobparts(t):
    L=t.split('\n')
    for j in range(len(L)):
        z=traits('\n'.join(L[j:]))
        if '\n'.join(L[j:]).strip() and z is not None: return '\n'.join(L[:j]),z
    return t,''
def jobtext(i):
    a,b=plain(HA[12][i]),plain(HB[12][i])
    if flat(a).lower()==flat(b).lower() or not b.strip(): return None
    s,z=jobparts(b); j=next((j for j in [i]+list(range(len(HA[12]))) if len(flat(jobparts(plain(HA[12][j]))[0]))>12 and flat(jobparts(plain(HA[12][j]))[0]).lower()==flat(s).lower()),None)
    if j is not None: s=sentC(cl(HC[12][j]),0)
    else: s=wrap(s.replace('Archer','Marksman') if i==77 else s)
    return (s+'\n'+z).strip('\n')
def grouptext(i):
    a,b=plain(HA[19][i]),plain(HB[19][i])
    if flat(a).lower()==flat(b).lower() or not b.strip(): return None
    return wrap(b.replace(' Job command',' job command').replace("Bludgeo's for hammer","Bludgeons with a hammer"),50)
DA=Data(A)
# ---- requirements of the jobs (9999_sys_jobcha_h.mes)
FULL=['Squire','Chemist','Knight','Archer','Monk','White Mage','Black Mage','Time Mage','Summoner','Thief','Orator','Mystic','Geomancer','Dragoon','Samurai','Ninja','Arithmetician','Bard','Dancer']
def direct(T,j):                           # T[j]=levels needed; only the ones that do not follow from another one
    r={k:v for k,v in enumerate(T[j]) if v>1}
    def implied(k,v,by,seen=()): return any(q==k and w>=v for q,w in enumerate(T[by])) or any(w and q not in seen and implied(k,v,q,seen+(q,)) for q,w in enumerate(T[by]))
    return {k:v for k,v in r.items() if not any(b!=k and implied(k,v,b) for b in r)}
def levels(E,at,w,n=19): return [[0]*19]+[[x for y in E[at+w*r:at+w*r+w] for x in(y>>4,y&15)][:19] for r in range(n)]
def prereq(T,j,F):
    d=direct(T,j); L=['%s level %d'%(F[k],v) for k,v in d.items()]
    if not L: return 'None'
    n=max(3,(len(L)+1)//2) if len(L)>3 else len(L)
    return '\n'.join('{t6}'.join(L[r::n]) for r in range(n))
def jobcha():
    from ivalice_txt import split; r={}; T=levels(E8,0x800660c4-L8,10); F=[{'Archer':'Marksman','Arithmetician':'Sage'}.get(x,x) for x in FULL]
    for i,s in enumerate(split(classic('9999_sys_jobcha_h.mes'))):
        c=cl(s); p=c.find('{8}Prereq')
        if p<0: continue
        head=c[:p]; q=prereq(T,i,F) if i<20 else None; k=0x4a+i if i<20 else next((k for k in range(1,74) if flat(sentC(cl(HC[12][k]),0))[:60] and flat(sentC(c,0))==flat(sentC(cl(HC[12][k]),0))),None)
        n=jobtext(k) if k else None
        if n: h=n+'\n'; head=h+'\n'*max(0,4-h.count('\n'))
        tail=c[p:] if q is None else '{8}Prerequisite%s:\n{0}'%('s' if q=='None' or '\n' in q or '{t6}' in q else '')+q
        if head+tail!=c: r[i]=head+tail
    return r
TYPO=(('corrupted. by','corrupted by'),('nulifies','nullifies'),('peridoically','periodically'),('Jump 255 tiles','Jump any height'),('jump 255 panels vertically','jump any height'),('X Potion','X-Potion'))
def last(k,i,t):                           # the remake's text or ours -> what is shown at the end
    c=cl(HC[k][i]) if i<len(HC[k]) else ''; z=t or c
    if t:
        for x,y in TYPO: z=z.replace(x,y)
    if k==13: z=re.sub(r'(\{t3\}(?:\{\d\})?)Archer',r'\1Marksman',z); z=re.sub(r'(\{t1\}(?:\{\d\})?)Arith\.',r'\1Sage',z)
    if k==15 and 'Arithmeticks' in z and 'Calc' not in plain(HB[15][i]): z=re.sub(r' ?Arithmeticks',lambda m:'',z); z=re.sub(r'\n +','\n',z); z=re.sub(r'\n\n+(?=\{8\})|\n+$',lambda m:'\n' if '{' in z[m.end():m.end()+1] else '',z); z=z.replace('\n^ {8}',' ^\n{8}').replace('\n^\n',' ^\n'); z=re.sub(r'\n\^$',' ^',z)
    if z.replace(WIDE,' ')==c: return None
    return z.replace(' {8}',WIDE+'{8}').replace('^'+WIDE,'^ ')
def alltexts():
    r={12:{},13:{},15:{},19:{}}
    for i in range(160): r[12][i]=last(12,i,jobtext(i))
    for i in range(256): r[13][i]=last(13,i,helptext(13,i))
    for i in range(512): r[15][i]=last(15,i,helptext(15,i))
    for i in range(188): r[19][i]=grouptext(i)
    return {k:{i:t for i,t in v.items() if t} for k,v in r.items()}
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8',errors='replace'); R=alltexts(); R[0]=jobcha(); print({k:len(v) for k,v in R.items()}); print('sin traducir',MISS.most_common(60))
    bad=0
    for k,v in R.items():
        for i,t in v.items():
            try: enc(t)
            except KeyError as e: print('letra',k,i,e,repr(t[:90])); bad+=1
            L=[re.sub(r'\{\w+\}','',l) for l in t.split('\n')]
            if len(L)>(12 if k==13 else 8 if k==15 else 7 if k==12 else 5) or max(map(len,L))>62: print('largo',k,i,len(L),max(map(len,L)))
    if len(sys.argv)>2:
        for i in map(int,sys.argv[2:]): print(f'--- {sys.argv[1]} {i}\n'+str(R[int(sys.argv[1])].get(i)))
