# ivalice_texarch.py: Classic's text files with the 1.3 rows put in -> dict(number of the text, (old bytes, new bytes)). Untouched rows stay byte for byte.
import sys,re,struct,zlib; from ivalice_texayu import *; from ivalice_txt import _p
import ivalice_txt as T
LIST=['0036_event_atchelp.lzw','0037_event_spell.mes','0038_event_sample.lzw','0039_event_world.lzw','0040_event_open.lzw','0041_event_join.lzw','0042_event_help.lzw','0043_event_wldhelp.lzw','9999_sys_abilityn.mes','9999_sys_commandn.mes','9999_sys_excommun.mes','9999_extend.lzw','9999_sys_jobcha_h.mes','9999_sys_jobn.mes']
NUM={n:i for i,n in enumerate(LIST)}      # the game's own numbers, checked against its table by the test
WHERE={'0036_event_atchelp.lzw':{12:12,13:13,15:15,19:19},'0042_event_help.lzw':{12:12,13:13,15:15,19:19},'0043_event_wldhelp.lzw':{12:12,13:13,15:15,19:19},
 '0038_event_sample.lzw':{6:'trabajo',7:'objeto',14:'habilidad',22:'grupo'},'0039_event_world.lzw':{6:'trabajo',7:'objeto',14:'habilidad',22:'grupo'},
 '0041_event_join.lzw':{4:'trabajo'},'9999_extend.lzw':{2:'trabajo'},'9999_sys_abilityn.mes':'habilidad','9999_sys_commandn.mes':'grupo','9999_sys_jobn.mes':'trabajo','9999_sys_jobcha_h.mes':0}
def cuts(s):                               # places (start,end) of every string
    r=[];i=a=0
    while i<len(s):
        if s[i]==0xfe: r.append((a,i)); i+=1; a=i; continue
        i+=arg(s,i)
    return r
def put(s,rows,ref,keep):                  # rows: number -> text; ref: the row of the main list, to be sure it is the same one
    o=bytearray();p=0;n=0
    for i,(a,b) in enumerate(cuts(s)):
        if i in rows:
            if s[a:b]!=ref[i]:
                if keep and a==b: continue # this copy leaves the row empty on purpose
                if not keep and a!=b and flat(cl(s[a:b]))!=flat(cl(ref[i])): SKIP.append((i,cl(s[a:b])[:40])); continue
            o+=s[p:a]+enc(rows[i]); p=b; n+=1
    return bytes(o+s[p:]),n
SKIP=[]
def build(texts=None,nam=None):
    texts=alltexts() if texts is None else texts; nam=NAMES if nam is None else nam; jc=jobcha() if texts else {}
    out={}
    for f,w in WHERE.items():
        d=classic(f); n=0
        if f.endswith('.mes'):
            L=[d[a:b] for a,b in cuts(d)]
            new,n=put(d,jc if w==0 else nam.get(w,{}),L if w==0 else {'habilidad':WC[14],'grupo':WC[22],'trabajo':WC[6]}[w],0)
        else:
            h=list(struct.unpack_from('<32I',d)); body=[]; order=sorted(set(h)); piece={}
            for q,a in enumerate(order): piece[a]=d[0x80+a:0x80+(order[q+1] if q+1<len(order) else len(d)-0x80)]
            for k,v in w.items():
                rows=texts.get(v,{}) if isinstance(v,int) else nam.get(v,{}); ref=HC[v] if isinstance(v,int) else {'habilidad':WC[14],'grupo':WC[22],'trabajo':WC[6],'objeto':WC[7]}[v]
                assert h.count(h[k])==1,(f,k); piece[h[k]],m=put(piece[h[k]],rows,ref,isinstance(v,int)); n+=m
            at={};o=b''
            for a in order: at[a]=len(o); o+=piece[a]
            new=struct.pack('<32I',*[at[x] for x in h])+o
        out[f]=(d,new,n)
    return out
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8',errors='replace')
    same=all(a==b for a,b,_ in build({},{}).values()); print('sin cambios sale identico:',same)
    for f,(a,b,n) in build().items():
        print(f'{f:28} filas {n:4} tamaño {len(a)} -> {len(b)}'); 
    print('sin tocar',SKIP[:20],len(SKIP)); print('sin traducir',MISS.most_common(9))
