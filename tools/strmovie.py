from pathlib import Path
from fusion import fusion
import numpy as np, json,re,struct,functools
from PIL import Image,ImageDraw,ImageFont
root=Path('work/source')
# MPEG-1 run-level tables from the local FFmpeg source reference.
tables=Path(__file__).with_name('mpeg12data.c').read_text()
def values(name):
    return [int(x,0) for x in re.findall(r'0x[0-9a-f]+|\d+',tables.split(name+'[')[1].split('{',1)[1].split('};')[0])]
nums=values('ff_mpeg1_vlc_table')
vlc=[format(a,f'0{b}b') for a,b in zip(nums[::2],nums[1::2])]
pairs=list(zip(values('ff_mpeg12_run'),values('ff_mpeg12_level')))
code=dict(zip(pairs,vlc))
token=re.compile('(?:'+('|'.join(vlc[:-2]))+')[01]|000001[01]{16}|10')
matrix=np.array(values('ff_mpeg1_default_intra_matrix')).reshape(8,8)
zig=sorted(range(64),key=lambda x:(x//8+x%8,x//8 if (x//8+x%8)%2 else -(x//8)))
D=np.cos(np.pi/16*np.outer(np.arange(8),np.arange(8)*2+1))/2
D[0]/=np.sqrt(2)
allcues=json.loads(Path('work/translation/en/subtitles.en.json').read_text())
def sectors(data):
    frames={}
    for i in range(0,len(data),2352):
        if data[i+18]&0x7f!=72:continue
        seq,n,f=struct.unpack_from('<HHI',data,i+28)
        parts=frames.setdefault(f-1,[])
        assert len(parts)==seq
        parts.append(i)
    return frames
def parse(b):
    count,magic,q,ver=struct.unpack_from('<4H',b)
    assert magic==0x3800 and ver==2
    s=''.join(format(x,'016b') for x in np.frombuffer(b[8:],dtype='<u2'))
    p=total=full=0
    groups=[]
    for x in range(32):
        start=p
        for y in range(15):
            for block in range(6):
                p+=10
                n=1
                while True:
                    m=token.match(s,p)
                    n+=1
                    if m is None:raise ValueError((x,y,block,p))
                    p=m.end()
                    if p-m.start()==2:break
                total+=n
                full+=n
            if y==11:groups.append((s[start:p],total))
            if y>=11:total=groups[-1][1]
    assert ((full+63)//64)*32==count,(full,count)
    return groups,q,total,s[p:p+16]
@functools.lru_cache(None)
def caption(cue,q,weight):
    text=cue
    img=Image.new('L',(512,48),0)
    draw=ImageDraw.Draw(img)
    font=fusion(12)
    lines=text.splitlines()
    for j,line in enumerate(lines):
        assert font.getlength(line)<508
        draw.text((256,17+(2*j+1-len(lines))*8),line,font=font,anchor='mm',fill=242)
    pixels=np.asarray(img,dtype=float).reshape(3,2,8,32,2,8).transpose(3,0,1,4,2,5).reshape(32,3,4,8,8)
    coeff=D@(pixels-128)@D.T
    ac=np.rint(coeff*8/(q*matrix*weight)).astype(int).reshape(32,3,4,64)[:,:,:,zig]
    ac[:,:,:,0]=np.rint(coeff[:,:,:,0,0]/2).astype(int)
    parts=[]
    total=0
    for col in ac:
        bits=''
        for mb in col:
            bits+='000000000010'*2
            total+=4
            for block in mb:
                bits+=format(block[0]&1023,'010b')
                last=0
                for j in np.flatnonzero(block[1:])+1:
                    v=int(block[j])
                    run=j-last-1
                    sym=code.get((run,abs(v)))
                    bits+=(sym+str(int(v<0)) if sym else f'000001{run:06b}{v&1023:010b}')
                    last=j
                    total+=1
                bits+='10'
                total+=2
        parts.append(bits)
    return parts,total
def patch(data,k):
    cues=allcues[k]
    from build import sector as fix
    out=bytearray(data)
    weights=[]
    for f,offsets in sectors(data).items():
        ci=next((j for j,(l,h,*_) in enumerate(cues) if l<=f<h),None)
        if ci is None:continue
        frame=b''.join(data[i+56:i+2072] for i in offsets)
        g,q,n,tail=parse(frame)
        assert tail.startswith('0111111111')
        for w in [1,1.1,1.2,1.3,1.4,1.6,1.8,2,2.5,3]:
            subs,ct=caption(cues[ci][2],q,w)
            bits=''.join(a+b for (a,_),b in zip(g,subs))+'0111111111'
            bits+='0'*(-len(bits)%32)
            if len(bits)//8+8<=len(frame):break
        else:raise ValueError(f)
        if w>=3:print(f,q,w,flush=True)
        weights.append(w)
        words=((n+ct+63)//64)*32
        header=struct.pack('<4H',words,0x3800,q,2)
        payload=header+np.frombuffer(int(bits,2).to_bytes(len(bits)//8,'big'),dtype='>u2').astype('<u2').tobytes()
        assert len(payload)<=len(frame)
        for j,i in enumerate(offsets):
            sec=bytearray(data[i:i+2352])
            assert fix(sec.copy())==sec
            sec[44:52]=header
            struct.pack_into('<I',sec,36,len(payload))
            sec[56:2072]=payload[j*2016:(j+1)*2016].ljust(2016,b'\0')
            out[i:i+2352]=fix(sec)
    print('caption frames',len(weights),'peak quant multiplier',max(weights))
    return out




def generate(data,k):
    import hashlib
    dest=root/(k+'.en.str')
    stamp=root/(k+'.cache.json')
    digest=lambda d:hashlib.sha256(d).hexdigest()
    key=digest(data+Path('tools/fonts/fusion-pixel-12px-proportional-latin.ttf').read_bytes()+json.dumps(allcues[k]).encode()+Path(__file__).read_bytes()+Path(__file__).with_name('mpeg12data.c').read_bytes())
    if stamp.exists() and dest.exists():
        b=dest.read_bytes()
        if json.loads(stamp.read_text())==[key,digest(b)]:return b
    b=patch(data,k)
    assert len(b)==len(data)
    dest.write_bytes(b)
    stamp.write_text(json.dumps([key,digest(b)]))
    return b
if __name__=='__main__':
    import sys
    for k in sys.argv[1:]:
        generate((root/(k+'.STR')).read_bytes(),k)
