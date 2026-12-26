# aplicar.py PATCH OUT.bin: original disc + PPF -> new disc (the original is only read)
import sys,os,shutil; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import ppf; from disc import ORIGINAL as ISO
out=sys.argv[2]; assert os.path.abspath(out).lower()!=os.path.abspath(ISO).lower()
p=ppf.read(sys.argv[1]); shutil.copyfile(ISO,out)
with open(out,'r+b') as f:
    size=os.path.getsize(out); last=max(x[0]+len(x[1]) for x in p['rec'])
    if last>size: f.truncate(-(-last//2352)*2352)
    for pos,d,u in p['rec']: f.seek(pos); f.write(d)
open(out[:-4]+'.cue','w').write(f'FILE "{os.path.basename(out)}" BINARY\n  TRACK 01 MODE2/2352\n    INDEX 01 00:00:00\n')
print('old size',size,'new size',os.path.getsize(out),'last write',last)
