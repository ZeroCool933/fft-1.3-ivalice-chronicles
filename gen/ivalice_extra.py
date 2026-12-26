# ivalice_extra.py: what this port adds on top of 1.3 in Enhanced (not in the 1.3 disc): the two hidden jobs of the game's own code (Dark Knight, Onion
# Knight) with their drawings, the bosses' commands ready for the player, the portraits the menus lack, and who joins. Every row changed here is in ROWS().
import sys,struct
AUX,ACT,ANIM,EFF,SETS,SETS2=0x786380,0x787a20,0x671da0,0x682500,0x67d210,0x67e340      # places in the file; SETS2 = commands from 0xe0
NEWDRAW={159:880,160:881,161:882,162:883}                       # look -> its classic file: Dark Knight (man, woman), Onion Knight (man, woman)
SANGUINE=0x166; DARK=(SANGUINE,0xb8,0xdb,0xdc,0x165)
SECOND={0x07:0x9c,0x17:0x33,0x26:0x34,0x28:0x35,0x3c:0x68,0x10:0x28,0x2d:0x38,0x2e:0x38,0x1b:0x3f,0x09:0x45,0x45:0x78,0x25:0x3d,0x24:0x70}  # boss -> his other command
EXTRAFACE=(0x33,0x35,0x36,0x37,0x38,0x39,0x3d,0x3f,0x41,0x42,0x44,0x46,0x47,0x49)
OWNFACE={0x11:8,0x28:0x80,0x2d:0x6c,0x2e:0x6d,0x56:0x6f}
def ROWS(E,X):                                                  # E: the program, X: the program with 1.3 -> {place in the file: bytes}
    r={}
    for a in(0xb8,0xdb,0xdc,0x165): r[AUX+8*a]=E[AUX+8*a:][:8]; r[ACT+20*a]=E[ACT+20*a:][:20]; r[ANIM+3*a]=E[ANIM+3*a:][:3]; r[EFF+2*a]=E[EFF+2*a:][:2]
    s=bytearray(E[ACT+20*0xb8:][:20]); assert s[8]==0x66; s[8]=0x65       # formula 101: 80 % of the blow, and the user gains it as HP. No row of the game asks for it
    r[AUX+8*SANGUINE]=E[AUX+8*0xb8:][:8]; r[ACT+20*SANGUINE]=bytes(s); r[ANIM+3*SANGUINE]=E[ANIM+3*0xa4:][:3]; r[EFF+2*SANGUINE]=E[EFF+2*0xa4:][:2]
    for a in(0x1e4,0x1e5): r[AUX+8*a]=E[AUX+8*a:][:8]
    g=bytearray(E[SETS2:SETS2+25]); assert g[3:7]==b'\x2d\xb8\xdb\xdc'; g[3]=SANGUINE&255; g[0]|=0x80; r[SETS2]=bytes(g)
    r[SETS+25*0x6b]=bytes(X[SETS+25*0x6c:][:25])                      # Zalera's own command is empty: what he uses in his battle
    return r
def portraits_rows(rd):                                         # portrait code of each look, five equal tables of words, and code -> face
    T=(0x680070,0x6807c0,0x681a90,0x6829f0,0x683a70); M=0x7146d0; free=[c for c in(*range(0x61,0x68),0x70,0x84,0x98,0x9d,0x9e,0x9f,0x53,*range(0x55,0x60)) if struct.unpack('<i',rd(M+4*c,4))[0]==-1]; used={struct.unpack('<H',rd(T[0]+2*i,2))[0] for i in range(211)}
    free=[c for c in free if c not in used]; r={}; assert struct.unpack('<i',rd(M+4*0x60,4))[0]==175 and 0x60 not in used; free.insert(0,0x60); assert len(free)>=len(EXTRAFACE),free      # 0x60 already gives look 0x33's face
    for i,c in zip(EXTRAFACE,free):
        for t in T: assert rd(t+2*i,2)==b'\0\0',hex(i); r[t+2*i]=struct.pack('<H',c)
        if c!=0x60: r[M+4*c]=struct.pack('<i',i)
    c=struct.unpack('<H',rd(T[0]+2*0x31,2))[0]; assert struct.unpack('<i',rd(M+4*c,4))[0]==-1; r[M+4*c]=struct.pack('<i',0x31)
    # these share the portrait of a drawing that 1.3 gave to someone else: a code of their own (8 and 0x80 already give theirs; 0x6c, 0x6d, 0x6f were for people this version lacks)
    for i,c in OWNFACE.items():
        assert c not in used
        for t in T: assert rd(t+2*i,2)==rd(T[0]+2*i,2); r[t+2*i]=struct.pack('<H',c)
        if struct.unpack('<i',rd(M+4*c,4))[0]!=i: assert c in(0x6c,0x6d,0x6f); r[M+4*c]=struct.pack('<i',i)
    return r
# ---- texts
CMD={0xe0:('Darkness',21,'Dark swordplay paid for with life. Its blows cut, drain and curse.'),
 0x1e:('Rend Arts',21,'Destroys the equipment of the target.'),0x53:('Choco Magicks',21,'Casts the magicks known to chocobos.'),0x49:('Fell Arts',21,'Command of the Ark Knight. Dark swordplay that cuts foes and drains them.'),
 0x67:('Gigas Magicks',23,"The Gigas's command. Clouds the mind of a foe or turns the flesh to stone."),0x68:('Eidolon Fury',23,"The Gigas's other command. Calls down the wrath of summoned eidolons."),
 0x6b:('Deathly Magicks',23,"The Death Seraph's command. Casts wide-reaching magicks of sleep, undeath, and ruin."),0x6c:('Deathly Magicks',23,"The Death Seraph's command. Casts wide-reaching magicks of sleep, undeath, and ruin."),
 0x6f:('Decree of Order',23,"The Bringer of Order's command. Summons natural disasters and passes sentence on foes."),0x70:('Dimension Sword',23,'Cuts through space itself and burns all to ash.'),
 0x73:('Impure Magicks',23,"The Impure's command. Casts foul magicks that corrupt body and mind."),0x77:('Wrath',23,"The Wroth's command. Afflicts foes with paralyzing terror and death."),
 0x78:('Tempest Magicks',23,"The Wroth's other command. Casts storms, blizzards, and magicks of destruction."),0x7b:('Angelic Magicks',23,"The High Seraph's command. Casts the forbidden magicks of the heavens."),
 0x7d:('Seraphic Magicks',23,"The Arch Seraph's command. Casts the ultimate forbidden magicks of the heavens."),0xad:('Serpent Magicks',23,"The serpentarius's command. Casts magicks of serpents and venom."),0xa1:('Items',2,'')}
ABIL={SANGUINE:('Sanguine Sword',26,"A dark cut that reaches a distant foe. The user gains part of the damage as HP.",500),0xb8:('Infernal Strike',26,"A dark cut that reaches a distant foe and takes MP for the user.",500),
 0xdb:('Crushing Blow',26,"A heavy ghostly sword falls on a distant foe. May inflict Stop.",300),0xdc:('Abyssal Blade',26,"Costs the user HP. A dark wave that hurts more the nearer the target stands.",1000),
 0x165:('Unholy Sacrifice',26,"Costs the user HP. A dark burst that hits every unit around. May inflict Slow.",1200),
 0x1e4:('HP Boost',38,"Increases the unit's maximum HP by 20%.",2000),0x1e5:('Vehemence',38,"Increases the damage the unit deals by 50%, but also the damage it takes.",400)}
JOB={160:('Dark Knight',224,35,"A fighter who trades life for dark power. The command Darkness has attacks that drain foes or cost the user HP."),
 161:('Onion Knight',0,36,"A novice who can wear any equipment but knows no abilities. Grows stronger as the unit masters other jobs, and has no equal at the highest level."),
 6:('Knight Errant',None,None,''),0x18:('Chocobo Sage',None,None,''),
 0x3c:('',None,None,"One of the Lucavi, whose flames devour all. Commands curses and the wrath of eidolons."),0x3e:('',None,None,"One of the Lucavi, lord of death. Casts magicks of sleep, undeath, and ruin over wide areas."),
 0x40:('',None,None,"One of the Lucavi, who metes out order by force. Commands natural disasters and passes sentence on foes."),0x41:('',None,None,"The leader of the Lucavi in the guise of an angel. Casts the forbidden magicks of the heavens."),
 0x43:('',None,None,"One of the Lucavi, a sovereign of corruption. Casts foul magicks that corrupt body and mind."),0x45:('',None,None,"One of the Lucavi, a being of boundless rage. Commands storms and magicks of destruction."),
 0x49:('',None,None,"The true form of the leader of the Lucavi. Casts the ultimate forbidden magicks of the heavens.")}
H='<color=abilityhint_cap_01><icon=104>%s</color>\n\n'
PAGE={35:H%'Job Overview'+""" - A fighter who trades life for dark power.
 - The job command Darkness enables attacks that drain foes or cost the
   user's own HP.
 - Unlocked at job level 8 in Geomancer, Dragoon, Samurai, and Ninja.

"""+H%'Usable Equipment'+""" - Hands: %s
 - Head: %s
 - Body: %s
 - Accessories: %s

"""+H%'Select Abilities'+""" <icon=105>Action Ability: Sanguine Sword
  - A dark cut that reaches a distant foe. The user gains part of the
    damage as HP.

 <icon=105>Action Ability: Unholy Sacrifice
  - Costs the user HP. Hits every unit around. May inflict Slow.

 <icon=107>Support Ability: Vehemence
  - Increases the damage the unit deals by 50%%, but also the damage it takes.""",
 36:H%'Job Overview'+""" - A novice who can wear any equipment but knows no abilities.
 - Its job level is half the number of other jobs mastered, plus the first.
 - Unlocked at job level 6 in Squire and Chemist.

"""+H%'Usable Equipment'+""" - Hands: %s
 - Head: %s
 - Body: %s
 - Accessories: %s"""}
def texts(R,E,CAT):
    ab,jo,jc,h=(R[k] for k in('ability','job','jobcommand','uijobabilityhelp'))
    for i,(n,ic,d,jp) in ABIL.items(): ab.put(i,'name',n); ab.put(i,'icon',ic); ab.put(i,'description',d); ab.put(i,'jp_cost_low',jp&255); ab.put(i,'jp_cost_high',jp>>8)
    for i,(n,ic,d) in CMD.items():
        jc.put(i,'name',n); jc.put(i,'icon',ic)
        if d: jc.put(i,'description',d)
    for i,(n,c,p,d) in JOB.items():
        if n: jo.put(i,'name',n)
        if d: jo.put(i,'description',d)
        if c is not None: jo.put(i,'job_command',c); jo.put(i,'ui_job_ability_help',p)
    for i in range(0x3c,0x4a): jo.put(i,'hidden_from_job_list',0)      # the menu leaves these people without equipment, abilities and jobs
    for i,t in PAGE.items():
        q=E[0x7843e9-9*49+49*(160 if i==35 else 161):][:49]; has=[n for n in range(1,32) if q[9+(n>>3)]>>(7-n%8)&1]
        import textwrap
        eq=tuple('\n   '.join(textwrap.wrap('/'.join(CAT[n] for n in has if lo<=n<hi) or 'None',68)) for lo,hi in((1,20),(20,23),(23,26),(26,32))); h.put(i,'text',t%eq)
def addrows(d,new,texts=()):                                             # NXD table with one number per row: rows added at the end. new: [(number, number of the row to copy)]
    from nxd import rows,u
    r,sz=rows(d); at={k[0]:o for k,o in r}; base,n=u(d,0x20),u(d,0x24); assert d[9] in(1,2) and [k for (k,),_ in r]==sorted(at) and min(k for k,_ in new)>max(at) and new==sorted(new)
    end=base+8*n; m=8*len(new); b=bytearray(d[:end]+bytes(m)+d[end:]); b+=bytes(-len(b)%4)
    for i in range(n): struct.pack_into('<I',b,base+8*i+4,u(d,base+8*i+4)+m)
    for j,(k,c) in enumerate(new):
        p=len(b); row=bytearray(d[at[c]:at[c]+sz])
        for q in texts: struct.pack_into('<i',row,q,struct.unpack_from('<i',row,q)[0]+at[c]+m-p)      # places of texts count from the row
        b+=row; struct.pack_into('<2I',b,end+8*j,k,p-(end+8*j))
    struct.pack_into('<I',b,0x24,n+len(new)); return bytes(b)
# (the drawing is the one of his battle: 1.3 gave Gafgarion's old one, 17, to a woman, and he uses 23)
# ---- who joins: conditions of the PS1 version (mod.py), his unit of the 1.3 battle, his own command known
JOIN={'Algus':(7,0x191,14,0,0),'Gafgarion':(17,0x19f,30,0xc3,0xc3),'Queklain':(67,0x1a0,30,0,0),'Izlude':(38,0x1a7,41,0,0),'Wiegraf':(40,0x1b0,41,0,0),
    'Velius':(60,0x1b0,41,0,0),'Zalmo':(16,0x1bd,45,0,0),'Celia':(45,0x1c8,50,0x18a,0x18a),'Lede':(46,0x1c8,50,0x18a,0x18a),'Elmdor':(27,0x1c8,50,0,0),
    'Zalera':(62,0x1c9,50,0,0),'Dycedarg':(9,0x1cb,52,0,0),'Adramelk':(69,0x1cb,52,0,0),'Zalbag':(8,0x1cb,53,0,0),
    'Rofel':(37,0x1b4,999,0x135,0x146),'Kletian':(39,0x1b6,999,0x139,0x146),'Balk':(43,0x1b7,999,0x13d,0x146),'Vormav':(36,0x1b8,999,0x141,0x146),'Hashmalum':(64,0x1b8,999,0x141,0x146)}
def joins(X,entd):                                              # 52 bytes each: progress, first event, last event, known (2), other command, demon, 4 of nothing, unit (40)
    o=b''
    for n,(i,e,p,a,b) in JOIN.items():
        U=[entd[e*640+40*u:][:40] for u in range(16)]; r=bytearray(next(q for k in(0,10) for q in U if q[k]==i)); demon=r[1]>>2&1; r[1]&=0xe0; r[0xa]=i; r[0x1d]=0xff
        s=X[0x7843e9-9*49+49*i]; t=X[SETS+25*s:][:25]; learned=sum(0x8000>>k for k in range(16) if t[3+k] or t[k//8]>>(7-k%8)&1); r[0xb]=SECOND.get(r[0],6 if r[0xb] in(6,0xa1) else 0)
        assert i<0x4a and learned; o+=struct.pack('<hHH',p,a or 0xffff,b)+struct.pack('>H',learned)+bytes([r[0xb],demon,0,0])+bytes(r)
    return o
def data(X,entd): return {0x30001:joins(X,entd),0x30002:b''.join(bytes(q) for q in SECOND.items())}
