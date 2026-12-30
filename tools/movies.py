from extract import *
import subprocess, collections
with src.open('rb') as f:
 for k,(l,n) in files(f).items():
    if not k.endswith(('.STR','.XDM','.DAT')):continue
    f.seek(l*2352)
    dest=root/Path(k).name
    if k.endswith('.DAT'):
        dest.write_bytes(read(f,l,n))
        continue
    raw=f.read(n//2048*2352)
    print(k,collections.Counter(raw[i+17:i+20].hex() for i in range(0,len(raw),2352)).most_common(10))
    if k.endswith('.XDM'):
        if k.endswith('SCENE1.XDM'):dest.write_bytes(raw)
        continue
    dest.write_bytes(raw)
    subprocess.run(['ffmpeg','-v','error','-y','-f','psxstr','-i',dest,'-an','-vf','fps=1,scale=192:-1,tile=5x8','-frames:v','2',dest.with_suffix('.%d.jpg')])
