# ivalice_codigo.py: the rule changes of 1.3 as patches of the Classic program -> work/codigo.json [[place, old, new], ...]
# run with the re-py python (keystone). New code lives in the free end of the code page, 0x4d5e00-0x4d6000.
import sys,os,json; import dx
from keystone import *
ks=Ks(KS_ARCH_X86,KS_MODE_64); B=dx.B; XA,ELEM,TARGET,ACTION=0x140E30750,0x140E3077A,0x140E307A0,0x140E307A8; R=[]; cave=[0x4d5e00]
def asm(t,at): 
    for n,v in(('XA',XA),('ELEM',ELEM),('TARGET',TARGET),('ACTION',ACTION)): t=t.replace('{'+n+'}',f'[rip+{n}_]')
    import re
    out=b''; lines=[l.strip() for l in t.split(';') if l.strip()]; lab={}
    for _ in range(4):                                         # addresses settle after a few rounds
        out=b''; pos=at
        for l in lines:
            if l.endswith(':'): lab[l[:-1]]=pos; continue
            m=re.search(r'\[rip\+(\w+)_\]',l)
            if m:
                v={'XA':XA,'ELEM':ELEM,'TARGET':TARGET,'ACTION':ACTION}[m[1]]; n=len(bytes(ks.asm(l.replace(m[0],'[rip+0x11223344]'),pos)[0])); l=l.replace(m[0],f'[rip+{v-pos-n}]')
            j=re.match(r'(j\w+) (\w+)$',l)
            if j and not j[2].startswith('0x'): l=f'{j[1]} {hex(lab.get(j[2],pos+40))}'
            c=bytes(ks.asm(l,pos)[0]); out+=c; pos+=len(c)
    return out
def put(a,new,n=None,must=None):
    n=n or len(new); old=dx.E[dx.off(a):dx.off(a)+n]; assert len(new)<=n and (must is None or old.hex()==must.replace(' ','')),(hex(a),old.hex()); R.append([a-B,old.hex(),(new+b'\x90'*(n-len(new))).hex()])
def far(a,n,code,back):                                        # code moved to the free place; n bytes at a become a jump
    at=B+cave[0]; c=asm(code+f'; jmp {hex(back)}',at); R.append([cave[0],'00'*len(c),c.hex()]); cave[0]+=(len(c)+15)//16*16; assert cave[0]<=0x4d6000; put(a,asm(f'jmp {hex(at)}',a),n)
# Equip Shield-like support also gives the next kind of equipment (0x10 -> 0x18)
far(0x140121dc2,9,'test al,8; je L; or byte ptr [rcx+0x53],0x18; L: ; mov dl,1',0x140121dcb)
# Float: wind hurts double. Oil: fire hurts double
far(0x140194d38,7,'mov r8,qword ptr {TARGET}; mov al,byte ptr [r8+0x63]; test al,0x40; je A; test byte ptr {ELEM},0x10; jmp C; A: ; test al,0x80; je Z; test byte ptr {ELEM},0x80; C: ; je Z; shl word ptr {XA},1; Z:',0x140194d3f)
# throw stone / dash: the knockback roll is always 99 against the target's number
put(0x14019771a,asm('mov edx,0x63',0x14019771a),8,'4123d0 03d0 c1fa0f')
# break and steal: monsters are no longer immune, and an empty head or body does not stop the hit
put(0x140195465,b'\0',1,'20')
for a,b in((0x14019561d,0x14019562f),(0x14019558f,0x1401955a1)): put(a,b'\xfe',1,'ff'); put(b,b'\x3e',1,'3d')
# Phoenix-like heal of an undead: a quarter of the maximum
put(0x1401979c6,asm(f'movzx eax,word ptr [rax+0x30]; shr eax,2; mov rcx,qword ptr {{ACTION}}; jmp 0x140197a0f',0x1401979c6),17)
# reactions: other effects than plus stats
put(0x140198441,bytes.fromhex('c6431594'),4,'c6431481'); put(0x1401983e8,bytes.fromhex('c6432030'),4,'c6431883'); put(0x140198471,bytes.fromhex('c6432180'),4,'c6431983')
# Wall no longer cancels the action: it turns any damage into 1
put(0x140198d1d,b'\xeb',1,'74')
far(0x140198e02,5,'cmp word ptr [rdi+6],0; je Z; test byte ptr [rsi+0x64],1; je Z; mov word ptr [rdi+6],1; Z: ; mov eax,0x3e7',0x140198e07)
# MP Switch: what the MP cannot pay goes to HP
far(0x140199c1a,0x140199c45-0x140199c1a,'''mov rdx,qword ptr {TARGET}; movzx eax,word ptr [rcx+6]; movzx r8d,word ptr [rcx+0xa]; add eax,r8d; mov r8d,0x3e7; cmp eax,r8d; cmovg eax,r8d; mov word ptr [rcx+0xa],ax;
 movzx r8d,word ptr [rdx+0x34]; cmp r8d,eax; jge E; sub eax,r8d; mov word ptr [rcx+6],ax; mov word ptr [rcx+0xa],r8w; mov byte ptr [rcx+0x27],0xa0; jmp F; E: ; mov word ptr [rcx+6],0; mov byte ptr [rcx+0x27],0x20; F: ; mov eax,0x1bd''',0x140199c98)
# the enemies see invisible units
put(0x1401c1e41,b'\xeb',1,'74')
if __name__=='__main__':
    json.dump(R,open('work/codigo.json','w')); print(len(R),'cambios; lugar libre usado',hex(cave[0]-0x4d5e00),'de 0x200')
    for a,o,n in R: print(hex(a),' | '.join(f'{k.mnemonic} {k.op_str}'.replace(' ptr ','') for k in dx.md.disasm(bytes.fromhex(n),a+B)) if len(n)>8 else o+' -> '+n)
    import collections
    print('quien llama a la de magia',[hex(x)[-6:] for x in dx.calls(0x140194d38)],'IA',[hex(x)[-6:] for x in dx.calls(0x1401c1df0)])
    dx.show(0x140220a10,22)
