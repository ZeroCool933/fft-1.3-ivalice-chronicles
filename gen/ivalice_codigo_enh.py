# ivalice_codigo_enh.py: the rule changes of 1.3 as patches of FFT_enhanced.exe -> work/codigo_enh.json. Same rules as ivalice_codigo.py (Classic).
# run with the re-py python. New code lives in the free end of the code page, rva 0x610c00-0x611000 (zeros in memory).
import sys,json,re; from enh import *
from keystone import *
ks=Ks(KS_ARCH_X86,KS_MODE_64); SY=dict(XA=0x1407B0770,ELEM=0x1407B079B,TARGET=0x14186AF68,ACTION=0x14186AF70); R=[]; cave=[0x610c00]
def asm(t,at):
    lines=[l.strip() for l in t.split(';') if l.strip()]; lab={}
    for _ in range(5):                                         # addresses settle after a few rounds
        out=b''; pos=at
        for l in lines:
            if l.endswith(':'): lab[l[:-1]]=pos; continue
            m=re.search(r'\{(\w+)\}',l)
            if m: n=len(bytes(ks.asm(l.replace(m[0],'[rip+0x11223344]'),pos)[0])); l=l.replace(m[0],f'[rip+{SY[m[1]]-pos-n}]')
            j=re.match(r'(j\w+) (\w+)$',l)
            if j and not j[2].startswith('0x'): l=f'{j[1]} {hex(lab.get(j[2],pos+40))}'
            c=bytes(ks.asm(l,pos)[0]); out+=c; pos+=len(c)
    return out
def put(a,new,n=None,must=None):
    n=n or len(new); old=N.b(a,n); assert len(new)<=n and (must is None or old.hex()==must.replace(' ','')),(hex(a),old.hex()); R.append([a-B,old.hex(),(new+b'\x90'*(n-len(new))).hex()])
def far(a,n,code,back,must=None):
    at=B+cave[0]; c=asm(code+f'; jmp {hex(back)}',at); R.append([cave[0],'00'*len(c),c.hex()]); cave[0]+=(len(c)+15)//16*16; assert cave[0]<=0x611000; put(a,asm(f'jmp {hex(at)}',a),n,must)
# Equip Shield-like support also gives the next kind of equipment (0x10 -> 0x18)
far(0x1402778b2,7,'test al,8; je L; or byte ptr [rcx+0x53],0x18; L:',0x1402778b9,'a8087403085153')
# Float: wind hurts double. Oil: fire hurts double
far(0x140305e64,7,'mov r8,qword ptr {TARGET}; mov al,byte ptr [r8+0x63]; test al,0x40; je A; test byte ptr {ELEM},0x10; jmp C; A: ; test al,0x80; je Z; test byte ptr {ELEM},0x80; C: ; je Z; shl word ptr {XA},1; Z:',0x140305e6b,'4c8b05fd505601')
# throw stone / dash: the knockback roll is always 99 against the target's number
put(0x140308a06,asm('mov edx,0x63',0x140308a06),8,'4123d0 03d0 c1fa0f')
# break and steal: monsters are no longer immune, and an empty head or body does not stop the hit
put(0x1403065e1,b'\0',1,'20')
for a,b in((0x140306799,0x1403067ab),(0x14030670b,0x14030671d)): put(a,b'\xfe',1,'ff'); put(b,b'\x07',1,'06')
# revive item on an undead: a quarter of the maximum
put(0x140308cb2,asm('movzx eax,word ptr [rax+0x30]; shr eax,2; mov rcx,qword ptr {ACTION}; jmp 0x140308cfb',0x140308cb2),17)
# reactions: other effects than plus stats
put(0x140309719,bytes.fromhex('c6431594'),4,'c6431481'); put(0x1403096c0,bytes.fromhex('c6432030'),4,'c6431883'); put(0x140309749,bytes.fromhex('c6432180'),4,'c6431983')
# Wall no longer cancels the action: it turns any damage into 1 (after the difficulty has had its say)
put(0x14030a172,b'\xeb',1,'74')
far(0x14030a31d,9,'cmp word ptr [rdx+6],0; je Z; mov rax,qword ptr {TARGET}; test byte ptr [rax+0x64],1; je Z; mov word ptr [rdx+6],1; Z: ; movzx eax,word ptr [rdx+6]; mov ecx,0x3e7',0x14030a326,'0fb74206b9e7030000')
# MP Switch: what the MP cannot pay goes to HP
far(0x14030bceb,0x14030bd1f-0x14030bceb,'''mov rdx,qword ptr {TARGET}; movzx eax,word ptr [r11+6]; movzx r8d,word ptr [r11+0xa]; add eax,r8d; mov r8d,0x3e7; cmp eax,r8d; cmovg eax,r8d; mov word ptr [r11+0xa],ax;
 movzx r8d,word ptr [rdx+0x34]; cmp r8d,eax; jge E; sub eax,r8d; mov word ptr [r11+6],ax; mov word ptr [r11+0xa],r8w; mov byte ptr [r11+0x27],0xa0; jmp F; E: ; mov word ptr [r11+6],0; mov byte ptr [r11+0x27],0x20; F: ; mov eax,0x1bd; mov word ptr [r11+0x10],ax''',0x14030bd1f)
# a demon of the player's party (no weapon, but sword skills in its command) counts as armed with a sword; the enemies stay as 1.3 has them
far(0x140277a20,17,'mov byte ptr [rbx+0x1b6],0; test byte ptr [rbx+6],0x20; je L; cmp byte ptr [rbx+2],0xff; je Q; or byte ptr [rbx+0x1b6],8; Q: ; jmp 0x140277bcc; L: ',0x140277a31,'f6430620c683b6010000000f859b010000')
# the enemies see invisible units
put(0x140321791,b'\xeb',1,'74')
if __name__=='__main__':
    json.dump(R,open('work/codigo_enh.json','w')); print(len(R),'cambios; lugar libre usado',hex(cave[0]-0x610c00),'de 0x400')
    for a,o,n in R:
        if len(n)>8: print(hex(a),' | '.join(f'{k.mnemonic} {k.op_str}'.replace(' ptr ','') for k in md.disasm(bytes.fromhex(n),a+B)))
