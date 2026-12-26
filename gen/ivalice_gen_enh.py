# ivalice_gen_enh.py [-v]: 1.3 as data for FFT_enhanced.exe -> dist/fft13e.dat. Same rule as Classic: 1.3 is the spec.
# Kept from the remake: rows empty in PS1 and 1.3, pictures of items, looks of an ability that 1.3 does not change, and what a battle needs for the
# remake's own scenes (names, places, signs over a unit). Its own balance on top of the battles and of the abilities is taken away.
import sys,os,re,struct,json,zlib,collections; import ivalice_gen as K
from ivalice_gen import D,T,A,B; from pac import Pac,G; import g2d
from nxd import *; import enhtxt, ivalice_extra as V
E=open(G+'FFT_enhanced.exe','rb').read(); SEC=[(0x1000,0x400,0x60fc00),(0x611000,0x610000,0x16a400),(0x77c000,0x77a400,0x1a3a00)]
rva=lambda o:next(v+o-f for v,f,n in SEC if f<=o<f+n)
same=lambda w:list(range(w))
# table -> place in the file, size of a row, where each PS1 byte goes, looks (keep the remake's when 1.3 does not change the row)
P={'trabajos':(0x7843e9-9*49,49,[k+(k>=13) for k in range(48)],0),'habilidades: datos comunes':(0x786380,8,same(8),0),'habilidades: accion':(0x787a20,20,same(14),0),
 'saltos':(0x787660,2,same(2),0),'carga del arquero':(0x787680,2,same(2),0),'requisitos de trabajos':(0x67e390,12,same(10),0),'objetos':(0x80ce90,12,same(12),0),
 'armas':(0x80da90,8,same(8),0),'escudos y armaduras':(0x80de90,2,same(2),0),'accesorios y consumibles':(0x80df70,1,same(1),0),'efectos de estado':(0x80dfa0,6,same(6),0),
 'bonos de objetos':(0x80e2a0,26,same(25),0),'grupos de habilidades':(0x67d210,25,same(25),0),'habilidades de monstruos':(0x67e4c0,5,same(5),0),'estados':(0x7873e0,16,same(16),0),
 'tesoros de los mapas':(0x781c40,6,[0,1,2,4],0),'animaciones':(0x671da0,3,same(3),1),'posturas de los dibujos':(0x672300,4,same(4),1),'efectos visuales':(0x682500,2,same(2),1)}
ONLY_NXD=('objetos por cazar',)
def build():
    out=[];rep=[]
    for n,p,a,w,c,f,v,cut,sz in T:
        if n in ONLY_NXD: continue
        o,st,at,looks=P[n]; x0,y0,l=D[p]; ch=eq=nw=0
        for i in range(c):
            x=x0[a-l+w*i:a-l+w*i+w]; y=bytearray(y0[a-l+w*i:a-l+w*i+w]); z=bytes(E[o+st*i+k] for k in at); ch+=x!=y; eq+=x==z
            if n!='requisitos de trabajos' and not any(x) and not any(y): continue
            if looks and x==y: continue
            if n=='objetos':
                for k in(0,1):
                    if x[k]==y[k]: y[k]=z[k]
            d=[(o+st*i+at[q],z[q],y[q]) for q in range(w) if z[q]!=y[q]]; nw+=bool(d); out+=d
        rep.append((n,c,eq,ch,nw))
    return out,rep
# ---- tables of texts and of the remake's own balance (nxd)
PK={}
def pack(p):
    if p not in PK: PK[p]=Pac(G+'data/enhanced/'+p)
    return PK[p]
def orig(t,en=0): p=pack('0004.en.pac' if en else '0004.pac'); return p.read(next(n for n in p.e if n.split('/')[-1]==t+'.nxd'))
def entry(d):
    b=bytearray(d); r,s=rows(d)
    for k,o in r:
        if k==(311,4): continue                                 # a person the remake adds to a scene, in a place that is empty in 1.3 too
        w=lambda c,f,*v:struct.pack_into('<'+f,b,o+c,*v)
        w(0x10,'I',0); w(0x14,'I',20); w(0x18,'9i',*[-1]*9)      # job; level of a job; command, second command, reaction, support, movement, head, body, accessory, right hand
        w(0x3c,'i',-1); w(0x50,'I',0); w(0x58,'I',0)             # left hand; abilities given and taken (how many)
        for c in(0x60,0x68,0x70,0x78): w(c,'I',0)                # growth by difficulty
        w(0x7c,'2h',-1,-1); w(0x80,'h',0); w(0x82,'2h',-1,-1); b[o+0x9a]=0       # level, job level, speed, brave, faith, abilities for free
    return bytes(b)
def action(d):
    b=bytearray(d); r,s=rows(d)
    for k,o in r: b[o+0x14:o+0x28]=b'\xff'*0x14
    return bytes(b)
def tree(d):                                                    # requirements drawn on the job tree
    from ivalice_texayu import levels,direct,E8,L8
    b=bytearray(d); r,s=rows(d); L=levels(E8,0x800660c4-L8,10); lost=[]
    for (k,),o in r:
        if k>19: continue
        q,n=u(d,o+0x10,2); old=list(struct.unpack_from(f'<{n}i',d,o+q)); z,n2=u(d,o+0x20,2); slot=dict(zip(old,struct.unpack_from(f'<{n2}i',d,o+z))); new=direct(L,k)
        lost+=[(k,j) for j in new if j not in old]; keep=[j for j in old if j in new]; lv,_=u(d,o+0x18,2)
        for i,j in enumerate(keep): struct.pack_into('<i',b,o+q+4*i,j); struct.pack_into('<h',b,o+lv+2*i,new[j]); struct.pack_into('<i',b,o+z+4*i,slot[j])
        for c in(0x14,0x1c,0x24): struct.pack_into('<I',b,o+c,len(keep))
    return bytes(b),lost
class Txt(enhtxt.Tab):                                          # a table whose texts can be changed: the new ones go at the end
    def __init__(s,f):
        super().__init__(f,V.addrows(orig(f,1),[(35,4),(36,4)],(4,8)) if f=='uijobabilityhelp' else orig(f,1)); s.old=orig(f,1); s.b=bytearray(s.d); s.col={n:(c,t) for c,n,t in s.c}; s.n_=0
    def t(s,k,n): return s.raw(k,s.col[n][0]).decode()
    def put(s,k,n,v):
        c,t=s.col[n]; o=s.at[k]
        if t.startswith('string'):
            if s.t(k,n)==v: return
            struct.pack_into('<i',s.b,o+c,len(s.b)-o-enhtxt.BASE[s.f]); s.b+=v.encode()+b'\0'
        else: struct.pack_into({'int32':'<i','uint32':'<I','uint8':'<B'}[t],s.b,o+c,v)
        s.n_+=1
    def done(s): s.b+=bytes(-len(s.b)%4); return bytes(s.b)
SHOW=('Effect','Removes','Element','Trigger','Terrain','Restores','Spell Effect','Ability','Abilities','Permanent','Battle Start','Immune','Boosts','Halves','Absorbs','Absorbs, Boosts','Weakness','Negates','All Stats','ATK','Speed','Move','Jump','Range')
NUM=('ATK','Speed','Move','Jump','All Stats','Range')
def parse(t):                                                   # text in Classic's layout -> (sentence, {label: value}, rest)
    L=t.split('\n'); 
    if L[0].startswith('{8}') and '{0}' not in L[0][-1:] and len(L)>1 and re.fullmatch(r'\{8\}[^{:]*\{0\}',L[0]): L=L[1:]
    s=[]
    while L and not L[0].startswith(('{8}','{t','{0}','{4}','^')): s.append(L.pop(0))
    r=' '.join(L); r=re.sub(r'\{0\}Squire.*','',r); lab={}; m=None
    for m in re.finditer(r'\{8\}([^{]*)\{0\}([^{]*)',r): lab[m[1].strip().rstrip(':')]=re.sub(r'[\u2003\s]+',' ',m[2]).strip()
    return re.sub(r'\s+',' ',' '.join(s)).strip(),lab
flat=lambda s:re.sub(r'[^a-z0-9]','',s.lower())
def words(lab,kind):
    o=[]
    for n in SHOW:
        if n in lab and (kind==13 or n not in NUM):
            v=lab[n].replace(' Cannot enter water.','').replace(' Dual Wield','').replace(' Doublehand','').strip(' ,')
            v=v.replace(' 2H',''); L=f'<color=151>{n}:</color> '
            if v: o.append(L+v+('' if n=='Range' else '.'))
    if any('Cannot enter water' in v for v in lab.values()): o.append('Cannot enter water.')
    return ' '.join(o)
def texts():
    from ivalice_texayu import alltexts,NAMES,HC,cl; X=alltexts(); R={}; info=[]
    at=lambda k,a,n:D['main'][k][a-0x8000f800:a-0x8000f800+n]
    def desc(tab,k,kind,col='description'):
        t=X[kind].get(k)
        if not t and kind==15 and k<len(HC[15]) and re.fullmatch(r'[A-Z]\d+',tab.t(k,col) or 'A0'): t=cl(HC[15][k])      # abilities of bosses the remake left without text: Classic's
        if not t: return
        s,l=parse(t.replace("it's user",'its user')); s0,l0=parse(cl(HC[kind][k])) if k<len(HC[kind]) else ('',{}); a,b=words(l,kind),words(l0,kind); own=tab.t(k,col)
        if flat(s)==flat(s0) and own and not re.fullmatch(r'[A-Z]\d+',own):      # 'A228' = a place the remake left without text
            if a==b: return
            if kind==13 and own: s=own.split('\n')[0]
        if s or a: tab.put(k,col,(s+'\n'+a).strip('\n') if a else s)
    ab=Txt('ability'); icon=collections.defaultdict(collections.Counter)
    for i in range(1,368):
        f=at(0,0x8005fbf0+14*i,14)
        if any(f): icon[f[8]][ab.get(i)['icon']]+=1
    for i in range(1,512):
        x,y=(at(k,0x8005ebf0+8*i,2) for k in(0,1))
        if (any(x) or any(y)) and i in ab.at:
            for n,v in(('jp_cost_low',y[0]),('jp_cost_high',y[1])):
                if ab.d[ab.at[i]+ab.col[n][0]]!=v: ab.put(i,n,v)
        if i in NAMES['habilidad']: ab.put(i,'name',NAMES['habilidad'][i])
        if i in ab.at: desc(ab,i,15)
        if i<368:
            p,q=(at(k,0x8005fbf0+14*i,14)[8] for k in(0,1))
            if p!=q and icon.get(q): ab.put(i,'icon',icon[q].most_common(1)[0][0])
    R['ability']=ab
    it=Txt('item'); cat=collections.defaultdict(collections.Counter)
    for i in range(1,254): cat[at(0,0x80062eb8+12*i,12)[5]][it.get(i)['ui_item_category']]+=1
    for i in range(1,254):
        if i in NAMES['objeto']:
            n=NAMES['objeto'][i]; l=n.lower(); pl=re.sub(r'fe$','ve',l)+'s'; pl=re.sub(r'(x|s|sh|ch)s$',r'\1es',pl)
            for c,v in(('name',n),('name_2',n),('singular',l),('plural',pl)): it.put(i,c,v)
            it.put(i,'noun_class',1 if l[0] in'aeiou' else 0)
        p,q=(at(k,0x80062eb8+12*i,12)[5] for k in(0,1))
        if p!=q and cat.get(q): it.put(i,'ui_item_category',cat[q].most_common(1)[0][0])
        desc(it,i,13)
    R['item']=it
    jo=Txt('job')
    for i in range(1,160):
        if i not in jo.at: continue
        if i in NAMES['trabajo']: jo.put(i,'name',NAMES['trabajo'][i])
        desc(jo,i,12); p,q=(at(k,0x800610b8+48*i,1)[0] for k in(0,1))
        if p!=q: jo.put(i,'job_command',q)
    R['job']=jo
    jc=Txt('jobcommand')
    for i in range(1,188):
        if i not in jc.at: continue
        if i in NAMES['grupo']: jc.put(i,'name',NAMES['grupo'][i])
        if i in X[19]: jc.put(i,'description',re.sub(r'\s+',' ',X[19][i]).strip())
    R['jobcommand']=jc
    po=Txt('poachitem'); sing=lambda i:(lambda c:c if c else '')(new(it,i,'singular'))
    for m in range(48):
        g=jo.get(0x5e+m); y=at(1,0x80066064+2*m,2)
        for c,v in(('poach_item',y[0]),('poach_item_rare',y[1])):
            k=g[c]
            if not k or k not in po.at: info.append(('sin caza',m)); continue
            if po.get(k)['item']!=v:
                po.put(k,'item',v); s=sing(v); t=po.t(k,'description')
                if 'produce' in t: po.put(k,'description',t[:t.index('produce')+8]+('an ' if s[:1].lower() in'aeioux' and s[:1] else 'a ')+s+'.')
    R['poachitem']=po; R['uijobabilityhelp']=pages(ab,jo); V.texts(R,E,CAT)
    return R,info
CAT="Bare-handed,Dagger,Ninja Blade,Sword,Knight's Sword,Katana,Axe,Rod,Staff,Flail,Gun,Crossbow,Bow,Instrument,Book,Polearm,Pole,Bag,Cloth,Shield,Helm,Hat,Hair Adornment,Armor,Clothing,Robe,Shoes,Armguard,Ring,Armlet,Cloak,Perfume".split(',')
enhtxt.BASE['uijobabilityhelp']=8
def fold(t,a,b,w=82):                                          # wrapped the way the game's own pages are
    import textwrap; return '\n'.join(textwrap.wrap(t,w,initial_indent=a,subsequent_indent=b))
def pages(ab,jo):                                               # the summary page of a job: equipment, chosen and innate abilities from the tables of 1.3
    h=Txt('uijobabilityhelp'); first={}
    for k in jo.at:
        i=jo.get(k)['ui_job_ability_help']
        if i and k<160: first.setdefault(i,k)
    row=lambda k,j:D['main'][k][0x800610b8-0x8000f800+48*j:][:48]
    def group(k,g):
        r=D['main'][k][0x80064a94-0x8000f800+25*g:][:25]; q=[x+256*(r[i>>3]>>(7-i%8)&1) for i,x in enumerate(r[3:19])]+[x+256*(r[2]>>(7-i)&1) for i,x in enumerate(r[19:25])]; return [x for x in q if x and x!=256]
    name={}; [name.setdefault(ab.t(i,'name'),i) for i in range(511,0,-1) if i in ab.at and ab.t(i,'name')]
    plain=lambda t:re.sub(r'<br>|\n',' ',re.sub(r'</?color[^>]*>','',re.sub(r'([^.!?:\s])\s*\n(?=<color)',r'\1.\n',t))).strip()
    kind=lambda i:(105,'Action') if i<422 else (106,'Reaction') if i<454 else (107,'Support') if i<486 else (108,'Movement')
    text=lambda i:fold(plain(new(ab,i,'description')) or '-','  - ','    ')
    for i,j in first.items():
        t=re.sub(r'\n +(?=\n)','\n',h.t(i,'text')); P_=re.split(r'(<color=abilityhint_cap_01><icon=104>[^<]*</color>\n\n)',t); sec=[[a,b] for a,b in zip(P_[1::2],P_[2::2])]; a,b=row(0,j),row(1,j); G=group(1,b[0])
        for q in sec:
            if 'Job Overview' in q[0] and new(jo,j,'description')!=jo.t(j,'description'): q[1]='\n'.join(fold(x,' - ','   ') for x in re.split(r'(?<=\.)\s+',plain(new(jo,j,'description'))) if x)+'\n\n'
            if 'Usable' in q[0] and a[9:13]!=b[9:13]:
                has=[n for n in range(1,32) if b[9+(n>>3)]>>(7-n%8)&1]; q[1]=''.join(fold('/'.join(CAT[n] for n in has if lo<=n<hi) or 'None',f' - {z}: ','   ')+'\n' for z,lo,hi in(('Hands',1,20),('Head',20,23),('Body',23,26),('Accessories',26,32)))+'\n'
            if 'Select' in q[0]:
                o=[]; seen=set()
                for m in re.finditer(r' <icon=(\d+)>([^:\n]*): ([^\n]*)\n((?:(?! <icon).*\n?)*)',q[1]):
                    k=name.get(m[3].strip()); parts=[name[p] for p in m[3].split('/') if p in name]
                    if k is None and parts and G and any(new(ab,p,'name')!=ab.t(p,'name') or p not in G for p in parts):   # 'Praise/Intimidate': one by one, as they are now
                        for p in parts:
                            if p in G and p not in seen: seen.add(p); n,z=kind(p); o.append(f' <icon={n}>{z} Ability: {new(ab,p,"name")}\n{text(p)}\n\n')
                        continue
                    if k is None and not parts and G!=group(0,a[0]): continue      # a set of abilities ('Aim (+1 to +20)') that the 1.3 took away or changed
                    if k and b[0]!=0 and G and k not in G: continue
                    seen.add(k); d=k and (new(ab,k,'name'),new(ab,k,'description'))!=(ab.t(k,'name'),ab.t(k,'description'))
                    o.append(f' <icon={kind(k)[0]}>{kind(k)[1]} Ability: {new(ab,k,"name")}\n{text(k)}\n\n' if d else m[0].rstrip('\n')+'\n\n')
                for k in G:
                    if len(o)>=3: break
                    if k not in seen and k in ab.at and new(ab,k,'name'): n,z=kind(k); o.append(f' <icon={n}>{z} Ability: {new(ab,k,"name")}\n{text(k)}\n\n')
                q[1]=''.join(sorted(o,key=lambda x:int(re.search(r'icon=(\d+)',x)[1])))
        x,y=([k for k in struct.unpack_from('<4H',z,1) if k] for z in(a,b))
        if x!=y:
            sec=[q for q in sec if 'Innate' not in q[0]]
            if y: sec.append(['<color=abilityhint_cap_01><icon=104>Innate Abilities</color>\n\n',''.join(f' <icon={kind(k)[0]}>{new(ab,k,"name")}\n{text(k)}\n\n' for k in y if k in ab.at)])
        z=P_[0]+''.join(a_+b_ for a_,b_ in sec); z=z.rstrip('\n')
        if z!=t.rstrip('\n'): h.put(i,'text',z)
    return h
def new(t,k,n): o=t.at[k]; q=o+enhtxt.BASE[t.f]+struct.unpack_from('<i',t.b,o+t.col[n][0])[0]; return bytes(t.b[q:t.b.index(0,q)]).decode()
COPYROW={17:28,44:48,59:33,86:151,151:134,28:137}              # looks that are now another one: its shadow, height and mouse area
def shape(d):
    b=bytearray(d); at={k[0]:o for k,o in rows(d)[0]}
    for i,j in COPYROW.items(): b[at[i]+8:at[i]+48]=d[at[j]+8:at[j]+48]
    return V.addrows(bytes(b),[(159,96),(160,97),(161,96),(162,97)])
HELP=(b'Change to a different job or learn new abilities.',b'Change jobs or learn abilities. Tab: hidden jobs.')
def line(d): assert d.count(HELP[0]+b'\0')==1 and len(HELP[0])==len(HELP[1]); return d.replace(*HELP)
def nxds():
    r=[]
    for n,f in(('charshape',shape),('overrideentrydata',entry),('overrideabilityactiondata',action),('generaljob',tree)):
        d=orig(n); z=f(d); z,l=z if isinstance(z,tuple) else (z,[]); r.append((n,d,z))
        if l: print('requisitos sin flecha en el arbol',l)
    R,info=texts(); r+=[(n,t.old,t.done()) for n,t in R.items()]; d=orig('ui',1); r.append(('ui',d,line(d))); return r,R,info
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8'); out,rep=build(); print('tabla: filas, iguales a PS1, cambia el 1.3, se escriben'); [print(f'  {n:28}',c,q,h,w) for n,c,q,h,w in rep]
    N,TX,info=nxds(); print({n:(len(a),len(b),TX[n].n_ if n in TX else '') for n,a,b in N},info[:5])
    files={224+k:B.read(f'BATTLE/ENTD{k+1}.ENT') for k in range(4)}
    for i,(n,a,b) in enumerate(N): files[0x10000+i]=struct.pack('<II',len(a),zlib.crc32(a))+b
    import ivalice_spr as W; o_,f_,x_=W.plan(); out+=o_; files.update(f_); files.update({0x20000+k:v for k,v in x_.items()}); files[0x30000]=b''.join(struct.pack('<II',*q) for q in W.remap())
    F_=W.portraits() if '-sin-retratos' not in sys.argv else {}      # slow: only when a drawing changes
    if F_: open('dist/0012.pac','wb').write(W.make_pack('ui',F_)); print('dibujos:',len(o_),'bytes de tablas,',len(f_),'archivos,',len(x_),'laminas,',len(F_)//2,'retratos -> dist/0012.pac')
    X=bytearray(E)
    for o,a,b in out: X[o]=b
    for o,v in list(V.ROWS(E,X).items())+[(rva and g2d.off(k),v) for k,v in V.portraits_rows(lambda a,n:E[g2d.off(a):][:n]).items()]: X[o:o+len(v)]=v
    files.update(V.data(X,b''.join(files[224+k] for k in range(4)))); out=[(o,E[o],X[o]) for o in range(len(E)) if E[o]!=X[o]]
    out.sort(); assert len({o for o,_,_ in out})==len(out); R=[]
    for o,a,b in out:
        r=rva(o)
        if R and r==R[-1][0]+len(R[-1][1]): R[-1][1].append(a); R[-1][2].append(b)
        else: R.append([r,bytearray([a]),bytearray([b])])
    for r,a,b in json.load(open('work/codigo_enh.json')): R.append([r,bytes.fromhex(a),bytes.fromhex(b)])
    ts=struct.unpack_from('<I',E,struct.unpack_from('<I',E,0x3c)[0]+8)[0]
    with open('dist/fft13e.dat','wb') as f:
        f.write(b'FT13'+struct.pack('<III',ts,len(R),len(files)))
        for r,a,b in R: f.write(struct.pack('<IH',r,len(a))+a+b)
        for n,d in sorted(files.items()): f.write(struct.pack('<II',n,len(d))+d)
    print(len(out),'bytes,',len(R),'cambios,',len(files),'archivos -> dist/fft13e.dat',os.path.getsize('dist/fft13e.dat'))
