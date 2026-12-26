# enhtxt.py TABLE ROW...: texts of an Enhanced table (extracted in work/nx) with the column names of the reference
import json,sys,struct,os; from nxd import *
S='work/nx/'
_j=None
def cols(f):
    global _j
    if _j is None: _j={j['name'].lower():j['members'] for j in map(json.loads,open('third_party/fft-tic-reference/structs.jsonl',encoding='utf-8')) if j['name'].startswith('NxdData')}
    return [(m['offset'],m['name'],m['type']) for m in _j['nxddata'+f+'row']]
BASE=dict(ability=8,item=4,job=8,jobcommand=8,poachitem=8)     # the noun block of a row counts from its own start
class Tab:
    def __init__(s,f,d=None): s.f=f; s.d=d or open(S+f+'.nxd','rb').read(); s.r,s.size=rows(s.d); s.at=dict((k[0] if len(k)==1 else k,o) for k,o in s.r); s.c=cols(f); s.n={c:n for c,n,t in s.c}
    def raw(s,k,c): o=s.at[k]; q=o+(0 if s.n[c].startswith('unknown') or s.n[c]=='name_x' else BASE[s.f])+struct.unpack_from('<i',s.d,o+c)[0]; return s.d[q:s.d.index(b'\0',q)]
    def get(s,k): return {n:(s.raw(k,c).decode() if t.startswith('string') else struct.unpack_from('<i' if '32' in t else '<h' if '16' in t else '<b',s.d,s.at[k]+c)[0]) for c,n,t in s.c if '[]' not in t}
if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8'); T=Tab(sys.argv[1]); print(len(T.r),'filas',hex(T.size),[(hex(c),n,t[:6]) for c,n,t in T.c])
    for k in sys.argv[2:]: print(k,{a:b for a,b in T.get(int(k)).items() if b not in('',0,-1)})
