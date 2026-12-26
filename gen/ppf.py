# ppf.py PATCH [DISC]: reads a PPF3 patch; short facts, and if DISC given checks the block and old data
import sys,struct
def read(p):
    b=open(p,'rb').read(); assert b[:5]==b'PPF30',b[:5]
    img,chk,undo=b[56],b[57],b[58]; o=60; block=b''
    if chk: block=b[o:o+1024]; o+=1024
    end=b.rfind(b'@BEGIN_FILE_ID.DIZ'); end=len(b) if end<0 else end
    r=[]
    while o<end:
        pos,n=struct.unpack_from('<QB',b,o); o+=9
        d=b[o:o+n]; o+=n; u=None
        if undo: u=b[o:o+n]; o+=n
        r.append((pos,d,u))
    return dict(img=img,chk=chk,undo=undo,block=block,rec=r,left=end-o,diz=b[end:end+3000])
if __name__=='__main__':
    p=read(sys.argv[1]); r=p['rec']
    print('image type',p['img'],'check',p['chk'],'undo',p['undo'],'records',len(r),'bytes',sum(len(x[1]) for x in r),'leftover',p['left'])
    print('range %x..%x'%(min(x[0] for x in r),max(x[0]+len(x[1]) for x in r)),'sectors',len({(x[0]+i)//2352 for x in r for i in (0,len(x[1])-1)}))
    if p['diz']: print(p['diz'][:1500])
    if len(sys.argv)>2:
        f=open(sys.argv[2],'rb'); f.seek(0,2); size=f.tell(); print('disc size',size)
        if p['chk']: f.seek(0x9320 if p['img']==0 else 0x80A0); print('block check',f.read(1024)==p['block'])
        same=bad=0
        for pos,d,u in r:
            f.seek(pos); q=f.read(len(d)); same+=q==d
            if u is not None: bad+=q!=u
        print('records already equal',same,'undo differs',bad)
